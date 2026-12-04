from django.contrib import admin, messages

from inventory.models import Inventory, Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "price", "slots", "created_at", "updated_at"]
    search_fields = ["name"]

    def get_deleted_objects(self, objs, request):
        deleted_objects, model_count, perms_needed, protected = (
            super().get_deleted_objects(objs, request)
        )
        if protected:
            self.message_user(
                request,
                "Cannot delete product: it is still referenced by inventory lines. "
                "Remove those lines first.",
                messages.ERROR,
            )
        return deleted_objects, model_count, perms_needed, protected


# Register your models here.
admin.site.register(Inventory)
