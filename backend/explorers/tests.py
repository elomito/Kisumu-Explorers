import io
from datetime import timedelta
from unittest import mock

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import override_settings
from django.contrib.auth.models import User
from django.core import mail
from django.core.cache import cache
from PIL import Image
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from .forms import TrailForm, VisitForm
from .models import Booking, Departure, Category, GalleryPhoto, Inquiry, Trail, TrailHighlight, VisitedLocation


def fake_image(name="t.jpg"):
    buf = io.BytesIO()
    Image.new("RGB", (10, 10), "green").save(buf, "JPEG")
    return SimpleUploadedFile(name, buf.getvalue(), content_type="image/jpeg")


@override_settings(MEDIA_ROOT="/tmp/ke-test-media")
class ApiTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.cat = Category.objects.create(name="Hiking")

    def test_trail_card_fields(self):
        Trail.objects.create(title="A", category=self.cat, location="L", image=fake_image(), show_on_home=True)
        Trail.objects.create(title="B", category=self.cat, location="L", is_published=False)
        data = self.client.get("/api/trails/").json()
        self.assertEqual([t["title"] for t in data], ["A"])
        self.assertEqual((data[0]["categoryName"], data[0]["showOnHome"]), ("Hiking", True))
        self.assertTrue(data[0]["image"].startswith("http"))

    def test_trail_shape_matches_frontend(self):
        t = Trail.objects.create(title="T", category=self.cat, location="L", group_size="Max 8", rating="4.9")
        TrailHighlight.objects.create(trail=t, text="Guide")
        d = self.client.get("/api/trails/").json()[0]
        self.assertEqual(d["groupSize"], "Max 8")
        self.assertEqual(d["highlights"], ["Guide"])

    def test_trail_slug_is_unique(self):
        first = Trail.objects.create(title="Kit Mikayi", category=self.cat, location="L")
        second = Trail.objects.create(title="Kit Mikayi", category=self.cat, location="L")
        self.assertEqual([first.slug, second.slug], ["kit-mikayi", "kit-mikayi-2"])

    def test_seed_can_run_twice(self):
        call_command("seed", stdout=io.StringIO())
        call_command("seed", stdout=io.StringIO())
        self.assertEqual(Trail.objects.count(), 6)
        self.assertEqual(Trail.objects.filter(show_on_home=True).count(), 6)

    def test_trail_category_is_normalised(self):
        Trail.objects.create(title="T", category=Category.objects.create(name="Boat Riding"), location="L")
        self.assertEqual(self.client.get("/api/trails/").json()[0]["category"], "boat-riding")

    def test_gallery_flags_and_filters(self):
        GalleryPhoto.objects.create(image=fake_image(), caption="feat", is_featured=True)
        GalleryPhoto.objects.create(image=fake_image(), caption="plain")
        GalleryPhoto.objects.create(image=fake_image(), caption="hidden", is_published=False)
        self.assertEqual(len(self.client.get("/api/gallery/").json()), 2)
        feat = self.client.get("/api/gallery/?featured=true").json()
        self.assertEqual([p["caption"] for p in feat], ["feat"])

    def test_route_stops_run_from_start_to_end_of_the_line(self):
        trail = Trail.objects.create(title="Kit Mikayi", category=self.cat, location="L", description="Rock")
        VisitedLocation.objects.create(trail=trail, x=1046, y=287)
        VisitedLocation.objects.create(name="Airport", x=250, y=510)
        data = self.client.get("/api/route/").json()
        self.assertEqual([s["name"] for s in data["stops"]], ["Airport", "Kit Mikayi"])
        self.assertEqual(data["path"][-1], [1046, 287])
        self.assertEqual(data["stops"][1]["description"], "Rock")
        trail.is_published = False
        trail.save()
        self.assertEqual(len(self.client.get("/api/route/").json()["stops"]), 1)

    def test_clicking_away_extends_the_line_and_it_can_be_shortened(self):
        form = VisitForm({"name": "Far", "spot": "1100,200", "is_published": True,
                          "route_change": '{"extend": [[1080, 250], [1100, 200]]}'})
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        form.save_route_change()
        data = self.client.get("/api/route/").json()
        self.assertEqual(data["path"][-1], [1100, 200])
        self.assertEqual((data["stops"][0]["x"], data["stops"][0]["y"]), (1100, 200))
        form = VisitForm({"name": "Far", "spot": "1100,200", "route_change": '{"shorten": true}'},
                         instance=VisitedLocation.objects.get())
        self.assertTrue(form.is_valid(), form.errors)
        form.save_route_change()
        self.assertEqual(self.client.get("/api/route/").json()["path"][-1], [1046, 287])

    def test_bad_spot_or_extension_is_ignored(self):
        self.assertFalse(VisitForm({"name": "A", "spot": "9999,1"}).is_valid())
        form = VisitForm({"name": "A", "spot": "300,300", "route_change": '{"extend": [["x", 1]]}'})
        self.assertEqual(form.route_change(), ([], False))

    def test_route_switch_on_trail_form(self):
        trail = Trail.objects.create(title="T", category=self.cat, location="L")
        data = {"title": "T", "slug": "t", "category": self.cat.pk, "location": "L", "reviews": 0, "order": 0}
        self.assertFalse(TrailForm({**data, "on_route": True}, instance=trail).is_valid())
        form = TrailForm({**data, "on_route": True, "spot": "300,400"}, instance=trail)
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        form.save_stop()
        self.assertEqual(VisitedLocation.objects.get(trail=trail).x, 300)
        form = TrailForm(data, instance=trail)
        self.assertTrue(form.is_valid(), form.errors)
        form.save_stop()
        self.assertFalse(VisitedLocation.objects.get(trail=trail).is_published)

    def test_inquiry_saved_and_honeypot(self):
        r = self.client.post("/api/inquiries/", {"name": "Amina", "email": "a@x.com", "groupSize": "2 people", "message": "Hi"}, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Inquiry.objects.get().group_size, "2 people")
        r = self.client.post("/api/inquiries/", {"name": "Bot", "email": "b@x.com", "website": "spam.com"}, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Inquiry.objects.count(), 1)

    def test_reservation_inquiry_records_trail(self):
        trail = Trail.objects.create(title="Riat Hills", category=self.cat, location="L")
        body = {"name": "A", "email": "a@x.com", "trail": trail.slug}
        self.assertEqual(self.client.post("/api/inquiries/", body, format="json").status_code, 201)
        self.assertEqual(Inquiry.objects.get().trail, trail)
        body["trail"] = "missing"
        self.assertEqual(self.client.post("/api/inquiries/", body, format="json").status_code, 400)

    @override_settings(TEAM_EMAILS=["team@example.com"])
    def test_inquiry_emails_team_and_visitor(self):
        trail = Trail.objects.create(title="Riat Hills", category=self.cat, location="L")
        body = {"name": "Amina\nOtieno", "email": "a@x.com", "message": "buy my stuff", "trail": trail.slug}
        self.assertEqual(self.client.post("/api/inquiries/", body, format="json").status_code, 201)
        team, visitor = mail.outbox
        self.assertEqual((team.to, team.reply_to), (["team@example.com"], ["a@x.com"]))
        self.assertEqual(team.subject, "New inquiry from Amina Otieno: Riat Hills")
        self.assertEqual(visitor.to, ["a@x.com"])
        self.assertNotIn("buy my stuff", visitor.body)
        self.client.post("/api/inquiries/", {**body, "website": "spam.com"}, format="json")
        self.assertEqual(len(mail.outbox), 2)

    def test_inquiry_is_kept_when_email_fails(self):
        body = {"name": "A", "email": "a@x.com"}
        with mock.patch("django.core.mail.EmailMessage.send", side_effect=OSError), self.assertLogs("explorers.emails"):
            self.assertEqual(self.client.post("/api/inquiries/", body, format="json").status_code, 201)
        self.assertEqual(Inquiry.objects.count(), 1)

    def test_inquiry_validation_and_throttle(self):
        self.assertEqual(self.client.post("/api/inquiries/", {"name": "x", "email": "bad"}, format="json").status_code, 400)
        for _ in range(6):
            r = self.client.post("/api/inquiries/", {"name": "x", "email": "x@x.com"}, format="json")
        self.assertEqual(r.status_code, 429)

    def test_api_is_read_only(self):
        self.assertEqual(self.client.post("/api/trails/", {}, format="json").status_code, 405)

    def test_admin_pages_load(self):
        self.client.force_login(User.objects.create_superuser("boss", "b@x.com", "pw"))
        trail = Trail.objects.create(title="A", category=self.cat, location="L")
        GalleryPhoto.objects.create(image=fake_image())
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 200)
        for model in ["category", "trail", "galleryphoto", "visitedlocation", "inquiry"]:
            url = reverse(f"admin:explorers_{model}_changelist")
            self.assertEqual(self.client.get(url).status_code, 200, model)
        edit_url = reverse("admin:explorers_trail_change", args=[trail.pk])
        self.assertContains(self.client.get(reverse("admin:explorers_trail_changelist")), f'href="{edit_url}" class=')

    def test_card_preview_is_wired_into_forms(self):
        self.client.force_login(User.objects.create_superuser("boss", "b@x.com", "pw"))
        page = self.client.get(reverse("admin:explorers_trail_add"))
        self.assertContains(page, 'data-preview-card="trail"')
        self.assertContains(page, "explorers/card_preview.js")
        for name in ["trail", "visitedlocation"]:
            page = self.client.get(reverse(f"admin:explorers_{name}_add"))
            self.assertContains(page, "data-route=")
            self.assertContains(page, "explorers/route_preview.js")

    def test_route_dropdown_offers_only_visible_adventures(self):
        self.client.force_login(User.objects.create_superuser("boss", "b@x.com", "pw"))
        Trail.objects.create(title="Visible one", category=self.cat, location="L")
        Trail.objects.create(title="Hidden one", category=self.cat, location="L", is_published=False)
        page = self.client.get(reverse("admin:explorers_visitedlocation_add"))
        self.assertContains(page, "Visible one")
        self.assertNotContains(page, "Hidden one")

    def test_admin_requires_login(self):
        self.assertEqual(self.client.get("/admin/").status_code, 404)
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 302)


@override_settings(TEAM_EMAILS=["team@example.com"])
class BookingTests(APITestCase):
    def setUp(self):
        cache.clear()
        category = Category.objects.create(name="Hiking")
        self.trail = Trail.objects.create(title="Riat Hills", category=category, location="L")
        today = timezone.localdate()
        self.date = Departure.objects.create(trail=self.trail, date=today + timedelta(days=7), seats=5)
        self.past = Departure.objects.create(trail=self.trail, date=today - timedelta(days=1), seats=5)

    def book(self, seats=2, departure=None, **extra):
        body = {"departure": (departure or self.date).pk, "name": "Amina", "email": "a@x.com",
                "phone": "0712 345 678", "seats": seats, **extra}
        return self.client.post("/api/bookings/", body, format="json")

    def dates(self):
        return self.client.get("/api/trails/riat-hills/").json()["departures"]

    def test_booking_holds_seats_and_emails_both(self):
        self.assertEqual(self.book().status_code, 201)
        self.assertEqual([(d["id"], d["seatsLeft"]) for d in self.dates()], [(self.date.pk, 3)])
        self.assertEqual([m.to for m in mail.outbox], [["team@example.com"], ["a@x.com"]])

    def test_cannot_overbook_or_book_closed_past_or_bad_requests(self):
        self.assertEqual(self.book(seats=6).status_code, 400)
        self.assertEqual(self.book(departure=self.past).status_code, 400)
        self.assertEqual(self.book(seats=0).status_code, 400)
        self.assertEqual(self.book(phone="call me").status_code, 400)
        self.assertEqual(Booking.objects.count(), 0)
        cache.clear()
        self.date.is_open = False
        self.date.save()
        self.assertEqual(self.book().status_code, 400)

    def test_admin_confirm_emails_and_cancel_frees_seats(self):
        self.book()
        mail.outbox.clear()
        self.client.force_login(User.objects.create_superuser("boss", "b@x.com", "pw"))
        url = reverse("admin:explorers_booking_changelist")
        pk = Booking.objects.get().pk
        self.client.post(url, {"action": "confirm", "_selected_action": [pk]})
        self.assertEqual(Booking.objects.get().status, "confirmed")
        self.assertEqual(len(mail.outbox), 1)
        self.client.post(url, {"action": "cancel", "_selected_action": [pk]})
        self.assertEqual(self.date.seats_left(), 5)
        self.assertEqual(self.client.get(url).status_code, 200)
        edit = reverse("admin:explorers_trail_change", args=[self.trail.pk])
        self.assertEqual(self.client.get(edit).status_code, 200)

