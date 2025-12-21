from fastapi import HTTPException, status, Request
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response
from typing import Callable
from app.core.tenant import current_tenant

class TenantMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # Skip tenant check for auth, docs and openapi.json endpoints
        if (request.url.path.startswith("/auth") or 
            request.url.path.startswith("/docs") or 
            request.url.path == "/openapi.json"):
            return await call_next(request)
            
        tenant_id = request.headers.get("X-Tenant-ID")
        if not tenant_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="X-Tenant-ID header is required"
            )
        current_tenant.set(tenant_id)
        return await call_next(request)