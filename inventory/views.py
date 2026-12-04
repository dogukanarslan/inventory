from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet

from inventory.models import Inventory, InventoryLine, Product
from inventory.serializers import (
    InventoryLineSerializer,
    InventorySerializer,
    ProductSerializer,
)
from inventory.services import get_owned_inventory


class ProductViewSet(ReadOnlyModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class InventoryViewSet(ModelViewSet):
    serializer_class = InventorySerializer

    def get_queryset(self):
        return Inventory.objects.filter(owner=self.request.user).prefetch_related(
            "lines__product"
        )

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class InventoryLineViewSet(ModelViewSet):
    serializer_class = InventoryLineSerializer

    def get_inventory(self):
        return get_owned_inventory(self.request.user, self.kwargs["inventory_pk"])

    def get_queryset(self):
        return InventoryLine.objects.filter(
            inventory=self.get_inventory()
        ).select_related("product")

    def perform_create(self, serializer):
        serializer.save(inventory=self.get_inventory())
