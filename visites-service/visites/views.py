from rest_framework import generics

from .models import DemandeVisite
from .serializers import DemandeVisiteSerializer


class VisiteListCreateView(generics.ListCreateAPIView):
    queryset = DemandeVisite.objects.all().order_by("-created_at")
    serializer_class = DemandeVisiteSerializer


class VisiteDetailView(generics.RetrieveAPIView):
    queryset = DemandeVisite.objects.all()
    serializer_class = DemandeVisiteSerializer


class VisitesDuBienView(generics.ListAPIView):
    serializer_class = DemandeVisiteSerializer

    def get_queryset(self):
        return DemandeVisite.objects.filter(
            bien_id=self.kwargs["bien_id"]
        ).order_by("-created_at")