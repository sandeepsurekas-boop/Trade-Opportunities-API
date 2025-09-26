from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Tuple
import time

class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        # Store request timestamps per IP address
        # {ip_address: [timestamp1, timestamp2, ...]}
        self.request_records: Dict[str, List[float]] = {}
        # Max requests per minute
        self.rate_limit = 60
        # Time window in seconds
        self.time_window = 60

    async def dispatch(self, request: Request, call_next):
        # Get client IP
        client_ip = request.client.host if request.client else "unknown"
        
        # Skip rate limiting for authentication endpoints
        if request.url.path == "/token":
            return await call_next(request)
        
        # Check if client has exceeded rate limit
        if self._is_rate_limited(client_ip):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded. Please try again later."
            )
        
        # Record this request
        self._record_request(client_ip)
        
        # Process the request
        response = await call_next(request)
        
        # Add rate limit headers
        remaining = self._get_remaining_requests(client_ip)
        response.headers["X-Rate-Limit-Limit"] = str(self.rate_limit)
        response.headers["X-Rate-Limit-Remaining"] = str(remaining)
        response.headers["X-Rate-Limit-Reset"] = str(int(time.time() + self.time_window))
        
        return response
    
    def _record_request(self, client_ip: str):
        """Record a request from the client IP"""
        current_time = time.time()
        
        if client_ip not in self.request_records:
            self.request_records[client_ip] = []
        
        # Add current timestamp
        self.request_records[client_ip].append(current_time)
        
        # Clean up old records
        self._cleanup_old_records(client_ip)
    
    def _cleanup_old_records(self, client_ip: str):
        """Remove records older than the time window"""
        if client_ip not in self.request_records:
            return
        
        current_time = time.time()
        cutoff_time = current_time - self.time_window
        
        # Keep only records newer than cutoff time
        self.request_records[client_ip] = [
            timestamp for timestamp in self.request_records[client_ip]
            if timestamp > cutoff_time
        ]
    
    def _is_rate_limited(self, client_ip: str) -> bool:
        """Check if client has exceeded rate limit"""
        if client_ip not in self.request_records:
            return False
        
        # Clean up old records first
        self._cleanup_old_records(client_ip)
        
        # Check if number of recent requests exceeds limit
        return len(self.request_records[client_ip]) >= self.rate_limit
    
    def _get_remaining_requests(self, client_ip: str) -> int:
        """Get remaining requests allowed for client"""
        if client_ip not in self.request_records:
            return self.rate_limit
        
        # Clean up old records first
        self._cleanup_old_records(client_ip)
        
        # Calculate remaining requests
        return max(0, self.rate_limit - len(self.request_records[client_ip]))