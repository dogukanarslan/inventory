from django.urls import path
from rest_framework.routers import SimpleRouter

from inventory.views import InventoryLineViewSet, InventoryViewSet

router = SimpleRouter()
router.register("", InventoryViewSet, basename="inventory")

line_list = InventoryLineViewSet.as_view({"get": "list", "post": "create"})
line_detail = InventoryLineViewSet.as_view(
    {
        "get": "retrieve",
        "put": "update",
        "patch": "partial_update",
        "delete": "destroy",
    }
)

urlpatterns = [
    path("<int:inventory_pk>/lines/", line_list, name="inventory-line-list"),
    path(
        "<int:inventory_pk>/lines/<int:pk>/",
        line_detail,
        name="inventory-line-detail",
    ),
    *router.urls,
]
