from rest_framework.viewsets import ModelViewSet

from inventory.models import Inventory
from inventory.serializers import InventorySerializer


class InventoryViewSet(ModelViewSet):
    serializer_class = InventorySerializer

    def get_queryset(self):
        return Inventory.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
