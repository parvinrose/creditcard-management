from .models import CustomUser, RolePermission

def has_permission(user: CustomUser, permission_name: str) -> bool:
    """
    Check if a user has a given permission.
    """
    if user.role is None:
        return False

    return RolePermission.objects.filter(
        role=user.role,
        permission__name=permission_name
    ).exists()

