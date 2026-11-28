from rest_framework.response import Response
from rest_framework.views import APIView

from inventory.models import Inventory
from inventory.serializers import InventorySerializer


class InventoryView(APIView):
    def get(self, request):
        inventories = Inventory.objects.all()
        serializer = InventorySerializer(inventories, many=True)
        return Response(serializer.data)
