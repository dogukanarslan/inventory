from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from inventory.models import Inventory
from inventory.serializers import InventorySerializer


class InventoryView(APIView):
    def get(self, request):
        inventories = Inventory.objects.all()
        serializer = InventorySerializer(inventories, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = InventorySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
