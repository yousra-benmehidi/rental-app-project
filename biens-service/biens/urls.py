from django.urls import include, path
from rest_framework.routers import SimpleRouter

from .views import BienViewSet, health

# trailing_slash=False so the paths match the contract: /biens, /biens/{id}.
router = SimpleRouter(trailing_slash=False)
router.register(r"biens", BienViewSet, basename="bien")

urlpatterns = [
    path("health", health, name="health"),
    path("", include(router.urls)),
]
