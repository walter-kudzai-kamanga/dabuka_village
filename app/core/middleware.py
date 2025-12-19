from starlette.middleware.base import BaseHTTPMiddleware
from app.core.tenant import current_tenant

class TenantMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        tenant_id = request.headers.get("X-Tenant-ID")
        if tenant_id:
            current_tenant.set(tenant_id)
        return await call_next(request)
