from django.urls import path, include
from rest_framework.routers import DefaultRouter
from core.api_views import ExpeditionViewSet, TravelerProfileViewSet, ExploreViewSet, VendorViewSet

router = DefaultRouter()
router.register(r'expedition', ExpeditionViewSet, basename='expedition')
router.register(r'profile', TravelerProfileViewSet, basename='profile')
router.register(r'explore', ExploreViewSet, basename='explore')
router.register(r'vendors', VendorViewSet, basename='vendors')

urlpatterns = [
    path('', include(router.urls)),
]
