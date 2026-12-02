from .models import SavedCar
from .views import is_inventory_manager


def site_context(request):
    saved_count = (
        SavedCar.objects.filter(user=request.user).count()
        if request.user.is_authenticated
        else 0
    )
    compare_count = len(request.session.get("compare_cars", []))
    return {
        "saved_count": saved_count,
        "compare_count": compare_count,
        "is_inventory_manager": is_inventory_manager(request.user),
    }
