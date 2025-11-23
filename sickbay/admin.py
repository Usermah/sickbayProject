from django.contrib import admin
from .models import Bed, Patient

@admin.register(Bed)
class BedAdmin(admin.ModelAdmin):
    list_display = ("code", "ward", "state", "patient")
    list_filter = ("ward", "state")
    search_fields = ("code", "patient__name")

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("name", "age", "gender", "admitted_at")
    search_fields = ("name",)

# Change the admin site header and title
admin.site.site_header = "Sick Bay Admin Portal"
# admin.site.site_title = "Sick Bay Admin Portal"
admin.site.index_title = "Welcome to the Sick Bay Dashboard"
