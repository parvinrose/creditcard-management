from django.http import HttpResponseForbidden
from functools import wraps

def role_required(allowed_roles=[]):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return HttpResponseForbidden("Login required")

            employee = getattr(request.user, "employee_profile", None)

            if not employee or employee.role.name not in allowed_roles:
                return HttpResponseForbidden("Permission Denied")

            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator

