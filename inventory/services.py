from django.shortcuts import get_object_or_404

from inventory.models import Inventory


def get_owned_inventory(user, inventory_pk):
    """Return an inventory only when it belongs to the requesting customer."""
    return get_object_or_404(Inventory, pk=inventory_pk, owner=user)
