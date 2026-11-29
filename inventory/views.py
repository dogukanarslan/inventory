from rest_framework.viewsets import ModelViewSet

from inventory.models import Inventory, InventoryLine
from inventory.serializers import InventoryLineSerializer, InventorySerializer
from inventory.services import get_owned_inventory


class InventoryViewSet(ModelViewSet):
    serializer_class = InventorySerializer

    def get_queryset(self):
        return Inventory.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class InventoryLineViewSet(ModelViewSet):
    serializer_class = InventoryLineSerializer

    def get_inventory(self):
        return get_owned_inventory(self.request.user, self.kwargs["inventory_pk"])

    def get_queryset(self):
        return InventoryLine.objects.filter(inventory=self.get_inventory())

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["inventory"] = self.get_inventory()
        return context

    def perform_create(self, serializer):
        serializer.save(inventory=self.get_inventory())
