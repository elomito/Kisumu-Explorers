import re

from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify
from rest_framework import serializers

from .models import Booking, Departure, GalleryPhoto, Inquiry, Trail


def image_urls(request, image):
    """Return (full url, thumbnail url). Thumbnail uses Cloudinary resizing when available."""
    if not image:
        return None, None
    url = image.url
    if url.startswith("/") and request is not None:
        url = request.build_absolute_uri(url)
    thumb = url
    if "res.cloudinary.com" in url and "/upload/" in url:
        thumb = url.replace("/upload/", "/upload/w_600,q_auto,f_auto/", 1)
    return url, thumb


class ImageMixin(serializers.Serializer):
    image = serializers.SerializerMethodField()
    thumbnail = serializers.SerializerMethodField()

    def get_image(self, obj):
        return image_urls(self.context.get("request"), obj.image)[0]

    def get_thumbnail(self, obj):
        return image_urls(self.context.get("request"), obj.image)[1]


class TrailSerializer(ImageMixin, serializers.ModelSerializer):
    groupSize = serializers.CharField(source="group_size")
    priceLabel = serializers.CharField(source="price_label")
    highlights = serializers.SlugRelatedField(many=True, read_only=True, slug_field="text")
    category = serializers.SerializerMethodField()
    categoryName = serializers.CharField(source="category.name", read_only=True)
    showOnHome = serializers.BooleanField(source="show_on_home", read_only=True)

    class Meta:
        model = Trail
        fields = [
            "id", "slug", "title", "subtitle", "tag", "category", "categoryName", "showOnHome", "location", "elevation", "difficulty",
            "duration", "groupSize", "price", "priceLabel", "rating", "reviews",
            "description", "highlights", "image", "thumbnail",
        ]

    def get_category(self, obj):
        return slugify(obj.category.name)  # the Discover page's filter id


class GalleryPhotoSerializer(ImageMixin, serializers.ModelSerializer):
    category = serializers.CharField(source="category.name", default=None)
    trail = serializers.CharField(source="trail.slug", default=None)
    featured = serializers.BooleanField(source="is_featured")

    class Meta:
        model = GalleryPhoto
        fields = ["id", "caption", "category", "trail", "featured", "image", "thumbnail"]


class DepartureSerializer(serializers.ModelSerializer):
    startTime = serializers.TimeField(source="start_time", format="%H:%M")
    seatsLeft = serializers.IntegerField(source="seats_left")

    class Meta:
        model = Departure
        fields = ["id", "date", "startTime", "seatsLeft"]


class TrailDetailSerializer(TrailSerializer):
    """One adventure with the dates that can still be booked."""

    departures = serializers.SerializerMethodField()

    class Meta(TrailSerializer.Meta):
        fields = [*TrailSerializer.Meta.fields, "departures"]

    def get_departures(self, trail):
        upcoming = trail.departures.filter(is_open=True, date__gte=timezone.localdate())
        return DepartureSerializer(upcoming, many=True).data


class BookingSerializer(serializers.ModelSerializer):
    departure = serializers.PrimaryKeyRelatedField(queryset=Departure.objects.all())
    # Honeypot, as on the inquiry form
    website = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = Booking
        fields = ["departure", "name", "email", "phone", "seats", "message", "website"]

    def validate_phone(self, value):
        digits = value.replace(" ", "").replace("-", "")
        if not re.fullmatch(r"\+?\d{9,15}", digits):
            raise serializers.ValidationError("Enter a phone number, e.g. 0712 345 678.")
        return digits

    def validate_departure(self, departure):
        if not (departure.is_open and departure.trail.is_published and departure.date >= timezone.localdate()):
            raise serializers.ValidationError("That date can no longer be booked.")
        return departure

    @transaction.atomic
    def create(self, validated_data):
        validated_data.pop("website", None)
        # Lock the date so two people cannot take the last seat at once
        departure = Departure.objects.select_for_update().get(pk=validated_data["departure"].pk)
        left = departure.seats_left()
        if validated_data["seats"] > left:
            message = f"Only {left} seats are left on that date." if left else "That date is full."
            raise serializers.ValidationError({"seats": [message]})
        return super().create(validated_data)


class RouteStopSerializer(serializers.Serializer):
    """One stop from route.route_stops()."""

    id = serializers.IntegerField()
    name = serializers.CharField()
    x = serializers.FloatField()
    y = serializers.FloatField()
    date_visited = serializers.DateField(allow_null=True)
    description = serializers.CharField(allow_blank=True)
    photo = serializers.SerializerMethodField()

    def get_photo(self, stop):
        return image_urls(self.context.get("request"), stop["image"])[1]


class InquirySerializer(serializers.ModelSerializer):
    groupSize = serializers.CharField(source="group_size", required=False, allow_blank=True)
    trail = serializers.SlugRelatedField(
        slug_field="slug", queryset=Trail.objects.published(),
        required=False, allow_null=True,
    )
    # Honeypot: real people never see/fill this. Bots usually do.
    website = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = Inquiry
        fields = ["name", "email", "groupSize", "message", "trail", "website"]

    def create(self, validated_data):
        validated_data.pop("website", None)
        return super().create(validated_data)
