from django.contrib import admin

from .models import Bien


@admin.register(Bien)
class BienAdmin(admin.ModelAdmin):
    list_display = ("titre", "type", "transaction", "ville", "prix", "statut")
    list_filter = ("transaction", "statut", "type")
    search_fields = ("titre", "ville")
    readonly_fields = ("created_at",)
