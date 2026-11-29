from rest_framework.exceptions import ValidationError
from rest_framework.serializers import ModelSerializer

from inventory.models import Inventory, InventoryLine
from inventory.services import line_name_exists


class InventoryLineSerializer(ModelSerializer):
    class Meta:
        model = InventoryLine
        fields = [
            "id",
            "name",
            "description",
            "price",
            "slots",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]

    def validate_name(self, value):
        name = value.strip()
        if not name:
            raise ValidationError("Name must not be empty.")

        inventory = self.context.get("inventory")
        if inventory is not None and line_name_exists(
            inventory, name, exclude_pk=getattr(self.instance, "pk", None)
        ):
            raise ValidationError(
                "You already have a line with this name in this inventory."
            )

        return value


class InventorySerializer(ModelSerializer):
    lines = InventoryLineSerializer(many=True, read_only=True)

    class Meta:
        model = Inventory
        fields = ["id", "title", "description", "lines", "created_at", "updated_at"]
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
