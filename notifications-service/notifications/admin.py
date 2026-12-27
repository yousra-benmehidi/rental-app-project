from django.contrib import admin

from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("sujet", "destinataire", "visite_id", "canal", "statut", "sent_at")
    list_filter = ("canal", "statut")
    search_fields = ("sujet", "destinataire")
    readonly_fields = ("sent_at",)
