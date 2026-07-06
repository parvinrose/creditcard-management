import time
from .models import ApiLog, ErrorLog

class ApiMonitoringMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = time.time()
        response = self.get_response(request)
        duration = (time.time() - start) * 1000

        ApiLog.objects.create(
            endpoint=request.path,
            method=request.method,
            response_time=round(duration, 2),
            status_code=response.status_code
        )

        if response.status_code >= 400:
            ErrorLog.objects.create(
                error_type=f"{response.status_code} Error",
                message="API failure",
                endpoint=request.path
            )

        return response
