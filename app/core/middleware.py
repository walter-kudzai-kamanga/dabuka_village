from fastapi import HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.tenant import current_tenant
class TenantMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        tenant_id = request.headers.get("X-Tenant-ID")
        if not tenant_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="X-Tenant-ID header is required"
            )
        current_tenant.set(tenant_id)
        return await call_next(request)