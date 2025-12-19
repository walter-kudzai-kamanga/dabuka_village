import redis, time
from starlette.middleware.base import BaseHTTPMiddleware

r = redis.Redis(host="localhost", port=6379, decode_responses=True)

class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        key = f"rate:{request.client.host}"
        current = r.get(key)
        if current and int(current) > 100:
            from fastapi import HTTPException
            raise HTTPException(429, "Rate limit exceeded")
        pipe = r.pipeline()
        pipe.incr(key, 1)
        pipe.expire(key, 60)
        pipe.execute()
        return await call_next(request)
