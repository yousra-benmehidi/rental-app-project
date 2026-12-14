"""Root URLs. The API, /health and /docs routes are added in step 3."""
from django.contrib import admin
from django.urls import path

urlpatterns = [
    path("admin/", admin.site.urls),
]
