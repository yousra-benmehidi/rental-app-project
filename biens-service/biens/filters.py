import django_filters

from .models import Bien


class BienFilter(django_filters.FilterSet):
    # URL param name differs from the model field, so it is declared explicitly.
    prix_max = django_filters.NumberFilter(field_name="prix", lookup_expr="lte")
    ville = django_filters.CharFilter(field_name="ville", lookup_expr="iexact")

    class Meta:
        model = Bien
        fields = ["transaction", "ville", "statut", "prix_max"]
