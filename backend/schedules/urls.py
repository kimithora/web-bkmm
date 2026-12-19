"""Routing URL API untuk aplikasi schedules."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ArtistGroupViewSet, GroupMemberViewSet, ScheduleViewSet

router = DefaultRouter()
router.register("groups", ArtistGroupViewSet, basename="artist-group")
router.register("members", GroupMemberViewSet, basename="group-member")
router.register("", ScheduleViewSet, basename="schedule")

urlpatterns = [path("", include(router.urls))]
