from django.urls import path

from . import views

urlpatterns = [
    path("visites", views.VisiteListCreateView.as_view()),
    path("visites/<int:pk>", views.VisiteDetailView.as_view()),
    path("biens/<int:bien_id>/visites", views.VisitesDuBienView.as_view()),
]