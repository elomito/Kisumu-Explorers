from rest_framework import mixins, status, viewsets
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .emails import send_booking_emails, send_inquiry_emails
from .models import Booking, GalleryPhoto, Inquiry, Trail
from .route import route_data
from .serializers import (
    GalleryPhotoSerializer, BookingSerializer, InquirySerializer,
    RouteStopSerializer, TrailDetailSerializer, TrailSerializer,
)


class PublishedViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only list and detail of everything ticked "Show on website"."""

    model = None

    def get_queryset(self):
        return self.model.objects.published()


class TrailViewSet(PublishedViewSet):
    model = Trail
    serializer_class = TrailSerializer
    lookup_field = "slug"

    def get_serializer_class(self):
        return TrailDetailSerializer if self.action == "retrieve" else TrailSerializer

    def get_queryset(self):
        return super().get_queryset().select_related("category").prefetch_related("highlights")


class GalleryPhotoViewSet(PublishedViewSet):
    """Filters: ?featured=true  ?category=Hiking  ?trail=<trail slug>"""

    model = GalleryPhoto
    serializer_class = GalleryPhotoSerializer

    def get_queryset(self):
        qs = super().get_queryset().select_related("category", "trail")
        params = self.request.query_params
        if params.get("featured") == "true":
            qs = qs.filter(is_featured=True)
        if params.get("category"):
            qs = qs.filter(category__name__iexact=params["category"])
        if params.get("trail"):
            qs = qs.filter(trail__slug=params["trail"])
        return qs


class RouteView(APIView):
    """The home page route: the line and its stops, in order."""

    def get(self, request):
        data = route_data()
        data["stops"] = RouteStopSerializer(data["stops"], many=True, context={"request": request}).data
        return Response(data)


class InquiryViewSet(mixins.CreateModelMixin, viewsets.GenericViewSet):
    queryset = Inquiry.objects.none()
    serializer_class = InquirySerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "inquiry"

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Honeypot filled in -> pretend success, save nothing.
        if not serializer.validated_data.get("website"):
            send_inquiry_emails(serializer.save())
        return Response({"ok": True}, status=status.HTTP_201_CREATED)


class BookingViewSet(mixins.CreateModelMixin, viewsets.GenericViewSet):
    queryset = Booking.objects.none()
    serializer_class = BookingSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "booking"

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not serializer.validated_data.get("website"):
            send_booking_emails(serializer.save())
        return Response({"ok": True}, status=status.HTTP_201_CREATED)
