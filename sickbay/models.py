from django.db import models
from django.contrib.auth import get_user_model

class Ward(models.TextChoices):
    MALE = "male", "Male Ward"
    FEMALE = "female", "Female Ward"
    ICU = "icu", "ICU"
    PEDIATRICS = "pediatrics", "Pediatrics"

class BedState(models.TextChoices):
    AVAILABLE = "available", "Available"
    OCCUPIED = "occupied", "Occupied"
    RESERVED = "reserved", "Reserved"

class Patient(models.Model):
    name = models.CharField(max_length=200)
    age = models.PositiveIntegerField(null=True, blank=True)
    gender = models.CharField(max_length=20, choices=[("male","Male"),("female","Female"),("other","Other")], default="male")
    diagnosis = models.TextField(blank=True)
    admitted_at = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.name

class Bed(models.Model):
    code = models.CharField(max_length=20, unique=True)  # e.g. B-100
    ward = models.CharField(max_length=20, choices=Ward.choices)
    state = models.CharField(max_length=20, choices=BedState.choices, default=BedState.AVAILABLE)
    patient = models.ForeignKey(Patient, null=True, blank=True, on_delete=models.SET_NULL, related_name="bed")

    def __str__(self):
        return self.code
