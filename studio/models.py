import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from .catalog import CHOICES, SOUNDS


def validate_levels(data):
    if (
        not isinstance(data, dict)
        or data.keys() != SOUNDS.keys()
        or not all(type(n) is int and 0 <= n <= 100 for n in data.values())
        or not any(data.values())
    ):
        raise ValidationError("Choose at least one audible sound and valid volumes.")


class Mix(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="mixes"
    )
    name = models.CharField(max_length=60)
    scene = models.CharField(max_length=20, choices=CHOICES)
    levels = models.JSONField(validators=[validate_levels])
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated"]
        indexes = [models.Index(fields=["owner", "-updated"])]

    def __str__(self):
        return self.name
