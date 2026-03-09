import time
import logging
from fastapi import Request

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def log_requests(request: Request, call_next):
    """Middleware สำหรับ log ทุก request"""
    start_time = time.time()
    
    # Process request
    response = await call_next(request)
    
    # Calculate duration
    duration = time.time() - start_time
    
    # Log
    logger.info(
        f"{request.method} {request.url.path} "
        f"- Status: {response.status_code} "
        f"- Duration: {duration:.3f}s"
    )
    
    # Add custom header
    response.headers["X-Process-Time"] = str(duration)
    
    return response


# เพิ่มใน main.py:
# from middleware import log_requests
# app.middleware("http")(log_requests)
