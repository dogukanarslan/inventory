from django.conf import settings
from django.db import models
from django.db.models.functions import Lower


class Inventory(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                Lower("title"), "owner", name="unique_inventory_title_per_owner"
            ),
        ]

    def __str__(self):
        return self.title + " " + self.description
