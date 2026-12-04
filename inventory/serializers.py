from rest_framework.exceptions import ValidationError
from rest_framework.serializers import ModelSerializer, PrimaryKeyRelatedField

from inventory.models import Inventory, InventoryLine, Product


class ProductSerializer(ModelSerializer):
    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "description",
            "price",
            "slots",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class InventoryLineSerializer(ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = PrimaryKeyRelatedField(
        queryset=Product.objects.all(),
        source="product",
        write_only=True,
        error_messages={"does_not_exist": "Product does not exist."},
    )

    class Meta:
        model = InventoryLine
        fields = ["id", "product", "product_id", "created_at", "updated_at"]
        read_only_fields = ["created_at", "updated_at"]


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
