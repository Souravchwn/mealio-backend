"""Rate limiting middleware."""

import time
from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.config import settings

class RateLimiterMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        self.rate_limit_records = {}
    
    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host if request.client else "unknown"
        
        now = time.time()
        
        if client_ip not in self.rate_limit_records:
            self.rate_limit_records[client_ip] = []
            
        # Clean old records
        self.rate_limit_records[client_ip] = [
            req_time for req_time in self.rate_limit_records[client_ip]
            if now - req_time < settings.API_RATE_LIMIT_PERIOD
        ]
        
        if len(self.rate_limit_records[client_ip]) >= settings.API_RATE_LIMIT:
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"detail": "Rate limit exceeded. Please try again later."}
            )
            
        self.rate_limit_records[client_ip].append(now)
        
        return await call_next(request)
