from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils.text import slugify

from .route_geometry import BASE_PATH


class PublishableQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_published=True)


class Publishable(models.Model):
    """Anything the team can show or hide on the website."""

    is_published = models.BooleanField("Show on website", default=True)

    objects = PublishableQuerySet.as_manager()

    class Meta:
        abstract = True


class Category(models.Model):
    name = models.CharField(max_length=60, unique=True, help_text="e.g. Hiking, Camping, Boat Riding")

    class Meta:
        verbose_name_plural = "categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Trail(Publishable):
    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True, help_text="Leave empty to create it from the title.")
    subtitle = models.CharField(max_length=80, blank=True, help_text='e.g. "Hiking Trail"')
    tag = models.CharField(max_length=40, blank=True, help_text='e.g. "Popular"')
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="trails")
    location = models.CharField(max_length=160)
    elevation = models.CharField(max_length=40, blank=True, help_text='e.g. "2,840 m"')
    difficulty = models.CharField(max_length=60, blank=True)
    duration = models.CharField(max_length=60, blank=True, help_text='e.g. "6-8 Hours"')
    group_size = models.CharField(max_length=60, blank=True, help_text='e.g. "Max 8 Explorers"')
    price = models.CharField(max_length=60, blank=True, help_text='Shown as typed, e.g. "KES 2,500 / person"')
    price_label = models.CharField(max_length=40, blank=True, help_text='e.g. "per person"')
    rating = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    reviews = models.PositiveIntegerField(default=0)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="trails/", blank=True)
    show_on_home = models.BooleanField("Show on home page", default=False, help_text="Adds a card to the home page.")
    order = models.PositiveIntegerField("Display order", default=0)

    class Meta:
        ordering = ["order", "title"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title) or "trail"
            slug, n = base, 2
            while Trail.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class TrailHighlight(models.Model):
    trail = models.ForeignKey(Trail, on_delete=models.CASCADE, related_name="highlights")
    text = models.CharField(max_length=160)

    def __str__(self):
        return self.text


class GalleryPhoto(Publishable):
    image = models.ImageField(upload_to="gallery/")
    caption = models.CharField(max_length=200, blank=True)
    category = models.ForeignKey(Category, null=True, blank=True, on_delete=models.SET_NULL, related_name="photos")
    trail = models.ForeignKey(Trail, null=True, blank=True, on_delete=models.SET_NULL, related_name="photos")
    is_featured = models.BooleanField("Featured", default=False, help_text="Show on the homepage / about page.")
    is_published = models.BooleanField("Show on website", default=True, help_text="Untick to hide without deleting.")
    order = models.PositiveIntegerField("Display order", default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "-created_at"]

    def __str__(self):
        return self.caption or f"Photo {self.pk}"


class VisitedLocation(Publishable):
    """A stop on the home page route: one of the adventures, or anywhere else we have been."""

    trail = models.OneToOneField(
        Trail, null=True, blank=True, on_delete=models.CASCADE, related_name="route_stop",
        verbose_name="Adventure", help_text="Pick one of your adventures, or leave empty and type a name.",
    )
    name = models.CharField(max_length=120, blank=True, help_text="Only needed for somewhere that is not an adventure.")
    # Where it sits, in pixels of the route picture. Set by clicking in the admin.
    x = models.FloatField("Across")
    y = models.FloatField("Down")
    date_visited = models.DateField(null=True, blank=True)
    description = models.CharField(max_length=240, blank=True)
    photo = models.ForeignKey(GalleryPhoto, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")

    class Meta:
        ordering = ["pk"]

    @property
    def display_name(self):
        return self.name or (self.trail.title if self.trail else "")

    def clean(self):
        if not self.name and not self.trail:
            raise ValidationError("Pick an adventure or type a name.")

    def __str__(self):
        return self.display_name


class RouteShape(models.Model):
    """How far the home page route has been extended. There is only ever one row."""

    extensions = models.JSONField(default=list, blank=True)

    @classmethod
    def load(cls):
        return cls.objects.filter(pk=1).first() or cls(pk=1)

    def path(self):
        return BASE_PATH + [point for points in self.extensions for point in points]


class Departure(models.Model):
    """A date on which an adventure can be booked."""

    trail = models.ForeignKey(Trail, on_delete=models.CASCADE, related_name="departures", verbose_name="Adventure")
    date = models.DateField()
    start_time = models.TimeField(null=True, blank=True)
    seats = models.PositiveIntegerField(validators=[MinValueValidator(1)], help_text="How many people can come.")
    is_open = models.BooleanField("Open for booking", default=True)

    class Meta:
        ordering = ["date", "start_time"]
        verbose_name = "trip date"

    def seats_booked(self):
        """Pending bookings hold their seats until the team cancels them."""
        if not self.pk:
            return 0
        return self.bookings.exclude(status=Booking.CANCELLED).aggregate(n=models.Sum("seats"))["n"] or 0

    def seats_left(self):
        return max(self.seats - self.seats_booked(), 0)

    def clean(self):
        if self.seats is not None and self.seats < self.seats_booked():
            raise ValidationError({"seats": f"{self.seats_booked()} seats are already booked."})

    def __str__(self):
        return f"{self.trail}, {self.date:%d %b %Y}"


class Booking(models.Model):
    PENDING, CONFIRMED, CANCELLED = "pending", "confirmed", "cancelled"
    STATUSES = [(PENDING, "Pending"), (CONFIRMED, "Confirmed"), (CANCELLED, "Cancelled")]

    # PROTECT: a date people have booked cannot be deleted by accident
    departure = models.ForeignKey(Departure, on_delete=models.PROTECT, related_name="bookings", verbose_name="Trip date")
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    seats = models.PositiveIntegerField("People", validators=[MinValueValidator(1)])
    message = models.TextField(blank=True, max_length=1000)
    status = models.CharField(max_length=10, choices=STATUSES, default=PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name}: {self.departure}"


class Inquiry(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    group_size = models.CharField(max_length=60, blank=True)
    trail = models.ForeignKey(
        Trail, null=True, blank=True, on_delete=models.SET_NULL, related_name="inquiries",
        help_text="Set when the visitor pressed Reserve on an adventure.",
    )
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    handled = models.BooleanField(default=False, help_text="Tick once someone has replied.")

    class Meta:
        verbose_name_plural = "inquiries"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.created_at:%d %b %Y})"
