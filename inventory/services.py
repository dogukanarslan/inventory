from django.shortcuts import get_object_or_404

from inventory.models import Inventory, InventoryLine


def get_owned_inventory(user, inventory_pk):
    """Return an inventory only when it belongs to the requesting customer."""
    return get_object_or_404(Inventory, pk=inventory_pk, owner=user)


def line_name_exists(inventory, name, exclude_pk=None):
    """Check whether a line name is already used in the given inventory."""
    duplicates = InventoryLine.objects.filter(
        inventory=inventory, name__iexact=name.strip()
    )
    if exclude_pk is not None:
        duplicates = duplicates.exclude(pk=exclude_pk)
    return duplicates.exists()
