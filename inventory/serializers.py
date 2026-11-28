from rest_framework.exceptions import ValidationError
from rest_framework.serializers import ModelSerializer

from inventory.models import Inventory


class InventorySerializer(ModelSerializer):
    class Meta:
        model = Inventory
        fields = ["id", "title", "description", "created_at", "updated_at"]
        read_only_fields = ["created_at", "updated_at"]

    def validate_title(self, value):
        title = value.strip()
        if not title:
            raise ValidationError("Title must not be empty.")

        request = self.context.get("request")
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated:
            duplicates = Inventory.objects.filter(owner=user, title__iexact=title)
            if self.instance is not None:
                duplicates = duplicates.exclude(pk=self.instance.pk)
            if duplicates.exists():
                raise ValidationError("You already have an inventory with this title.")

        return value
