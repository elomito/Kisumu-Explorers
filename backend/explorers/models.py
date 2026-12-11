from django.db import models
from django.utils.text import slugify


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


class Place(Publishable):
    name = models.CharField(max_length=120)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="places")
    image = models.ImageField(upload_to="places/")
    trail = models.ForeignKey(
        "Trail", null=True, blank=True, on_delete=models.SET_NULL, related_name="places",
        help_text="The adventure opened by this place's booking button.",
    )
    description = models.TextField(blank=True, help_text="Shown when someone opens the place card.")
    order = models.PositiveIntegerField("Display order", default=0, help_text="Smaller numbers show first.")

    class Meta:
        ordering = ["order", "name"]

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
    place = models.ForeignKey(Place, null=True, blank=True, on_delete=models.SET_NULL, related_name="place_photos")
    trail = models.ForeignKey("Trail", null=True, blank=True, on_delete=models.SET_NULL, related_name="photos")
    is_featured = models.BooleanField("Featured", default=False, help_text="Show on the homepage / about page.")
    is_published = models.BooleanField("Show on website", default=True, help_text="Untick to hide without deleting.")
    order = models.PositiveIntegerField("Display order", default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "-created_at"]

    def __str__(self):
        return self.caption or f"Photo {self.pk}"


class VisitedLocation(Publishable):
    """A dot on the 'Go places with us' illustration. x/y are percentages of the image."""

    name = models.CharField(max_length=120)
    date_visited = models.DateField(null=True, blank=True)
    order = models.PositiveIntegerField(help_text="Position along the line: 1 is first, 2 second, ...")
    x_percent = models.DecimalField("Across (%)", max_digits=5, decimal_places=2, help_text="0 = left edge, 100 = right edge")
    y_percent = models.DecimalField("Down (%)", max_digits=5, decimal_places=2, help_text="0 = top edge, 100 = bottom edge")
    description = models.CharField(max_length=240, blank=True)
    photo = models.ForeignKey(GalleryPhoto, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"{self.order}. {self.name}"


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
