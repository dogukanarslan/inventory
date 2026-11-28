from rest_framework.routers import SimpleRouter

from inventory.views import InventoryViewSet

router = SimpleRouter()
router.register("", InventoryViewSet, basename="inventory")

urlpatterns = router.urls
