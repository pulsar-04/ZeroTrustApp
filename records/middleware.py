from .models import AuditLog

class ZeroTrustAuditMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')


        response = self.get_response(request)


        if not request.path.startswith('/static/') and not request.path.startswith('/favicon'):
            AuditLog.objects.create(
                user=request.user if request.user.is_authenticated else None,
                ip_address=ip,
                endpoint=request.path,
                method=request.method,
                status_code=response.status_code
            )

        return response