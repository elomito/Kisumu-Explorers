import io

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import override_settings
from django.contrib.auth.models import User
from django.core.cache import cache
from PIL import Image
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import Category, GalleryPhoto, Inquiry, Place, Trail, TrailHighlight, VisitedLocation


def fake_image(name="t.jpg"):
    buf = io.BytesIO()
    Image.new("RGB", (10, 10), "green").save(buf, "JPEG")
    return SimpleUploadedFile(name, buf.getvalue(), content_type="image/jpeg")


@override_settings(MEDIA_ROOT="/tmp/ke-test-media")
class ApiTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.cat = Category.objects.create(name="Hiking")

    def test_only_published_places(self):
        Place.objects.create(name="A", category=self.cat, image=fake_image(), is_published=True)
        Place.objects.create(name="B", category=self.cat, image=fake_image(), is_published=False)
        data = self.client.get("/api/places/").json()
        self.assertEqual([p["name"] for p in data], ["A"])
        self.assertEqual(data[0]["category"], "Hiking")
        self.assertTrue(data[0]["image"].startswith("http"))

    def test_trail_shape_matches_frontend(self):
        t = Trail.objects.create(title="T", category=self.cat, location="L", group_size="Max 8", rating="4.9")
        TrailHighlight.objects.create(trail=t, text="Guide")
        d = self.client.get("/api/trails/").json()[0]
        self.assertEqual(d["groupSize"], "Max 8")
        self.assertEqual(d["highlights"], ["Guide"])

    def test_trail_slug_is_unique_and_places_link_to_it(self):
        first = Trail.objects.create(title="Kit Mikayi", category=self.cat, location="L")
        second = Trail.objects.create(title="Kit Mikayi", category=self.cat, location="L")
        self.assertEqual([first.slug, second.slug], ["kit-mikayi", "kit-mikayi-2"])
        Place.objects.create(name="A", category=self.cat, image=fake_image(), trail=first)
        self.assertEqual(self.client.get("/api/places/").json()[0]["trailSlug"], "kit-mikayi")
        first.is_published = False
        first.save()
        self.assertIsNone(self.client.get("/api/places/").json()[0]["trailSlug"])

    def test_seed_can_run_twice(self):
        call_command("seed", stdout=io.StringIO())
        call_command("seed", stdout=io.StringIO())
        self.assertEqual(Trail.objects.count(), 6)
        self.assertEqual(Place.objects.get(name="Riat Hills").trail.slug, "riat-hills")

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

    def test_visited_ordered_with_xy(self):
        VisitedLocation.objects.create(name="Two", order=2, x_percent=60, y_percent=30)
        VisitedLocation.objects.create(name="One", order=1, x_percent=10.5, y_percent=80)
        d = self.client.get("/api/visited/").json()
        self.assertEqual([v["name"] for v in d], ["One", "Two"])
        self.assertEqual(d[0]["x"], 10.5)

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

    def test_inquiry_validation_and_throttle(self):
        self.assertEqual(self.client.post("/api/inquiries/", {"name": "x", "email": "bad"}, format="json").status_code, 400)
        for _ in range(6):
            r = self.client.post("/api/inquiries/", {"name": "x", "email": "x@x.com"}, format="json")
        self.assertEqual(r.status_code, 429)

    def test_api_is_read_only(self):
        self.assertEqual(self.client.post("/api/places/", {}, format="json").status_code, 405)

    def test_admin_pages_load(self):
        self.client.force_login(User.objects.create_superuser("boss", "b@x.com", "pw"))
        Place.objects.create(name="A", category=self.cat, image=fake_image())
        GalleryPhoto.objects.create(image=fake_image())
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 200)
        for model in ["category", "place", "trail", "galleryphoto", "visitedlocation", "inquiry"]:
            url = reverse(f"admin:explorers_{model}_changelist")
            self.assertEqual(self.client.get(url).status_code, 200, model)
        place = Place.objects.get()
        edit_url = reverse("admin:explorers_place_change", args=[place.pk])
        self.assertContains(self.client.get(reverse("admin:explorers_place_changelist")), f'href="{edit_url}" class=')

    def test_card_preview_is_wired_into_forms(self):
        self.client.force_login(User.objects.create_superuser("boss", "b@x.com", "pw"))
        for model in ["place", "trail"]:
            page = self.client.get(reverse(f"admin:explorers_{model}_add"))
            self.assertContains(page, f'data-preview-card="{model}"')
            self.assertContains(page, "explorers/card_preview.js")

    def test_admin_requires_login(self):
        self.assertEqual(self.client.get("/admin/").status_code, 404)
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 302)
