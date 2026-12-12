from django.urls import path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter(trailing_slash=True)
router.register("trails", views.TrailViewSet, basename="trail")
router.register("gallery", views.GalleryPhotoViewSet, basename="gallery")
router.register("inquiries", views.InquiryViewSet, basename="inquiry")

router.register("bookings", views.BookingViewSet, basename="booking")

urlpatterns = [path("route/", views.RouteView.as_view(), name="route"), *router.urls]
