
import logging
import secrets
import time
import uuid
from fastapi import FastAPI, HTTPException, status,Depends,Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi import Request
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address


from backend.database import test_db_connection
from backend.schemas import (
    HealthResponse,
    QueryRequest,
    QueryResponse,
)
from config.settings import settings
from orchestration.graph import rmg_app

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger(__name__)
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-powered Resource Management Group Multi-Agent System",
    debug=settings.DEBUG
)
app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "X-API-Key"],
)

@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)

    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = (
        "strict-origin-when-cross-origin"
    )
    response.headers["Permissions-Policy"] = (
        "camera=(), microphone=(), geolocation=()"
    )

    return response

@app.middleware("http")
async def request_tracking_middleware(request, call_next):
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id

    start_time = time.perf_counter()

    try:
        response = await call_next(request)

        duration_ms = (time.perf_counter() - start_time) * 1000

        response.headers["X-Request-ID"] = request_id

        logger.info(
            "Request completed | ID: %s | Method: %s | Path: %s | "
            "Status: %s | Duration: %.2f ms",
            request_id,
            request.method,
            request.url.path,
            response.status_code,
            duration_ms
        )

        return response

    except Exception as exc:
        logger.error(
            "Request failed | ID: %s | Error type: %s",
            request_id,
            type(exc).__name__
        )
        raise

def verify_api_key(
    x_api_key: str | None = Header(default=None, alias="X-API-Key")
):
    """Authenticate API requests using a secret API key."""

    expected_key = settings.RMG_API_KEY.get_secret_value()

    if (
        not x_api_key
        or not secrets.compare_digest(x_api_key, expected_key)
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key.",
            headers={"WWW-Authenticate": "ApiKey"}
        )



@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["Health"]
)
def health_check():
    """Check application and database availability."""

    database_available = test_db_connection()

    if database_available:
        return HealthResponse(
            status="healthy",
            database="connected"
        )

    logger.warning("Health check detected unavailable database.")

    return HealthResponse(
        status="degraded",
        database="unavailable"
    )


@app.post("/api/v1/query", response_model=QueryResponse, tags=["RMG"])
@limiter.limit("10/minute")
def execute_query(
    request: Request,
    query_request: QueryRequest,
    _: None = Depends(verify_api_key)
):
    """Execute a natural-language query through the RMG graph."""

    try:
        result = rmg_app.invoke({"user_query": query_request.user_query})

        criteria = result.get("query_criteria", {})

        return QueryResponse(
            status="success",
            intent=criteria.get("intent"),
            execution_status=result.get("execution_status"),

            associate_count=result.get("associate_count"),
            associates=result.get("associates", []),

            project=result.get("project"),
            project_requirements=result.get(
                "project_requirements", []
            ),

            matched_candidates=result.get(
                "matched_candidates", []
            ),

            allocation_summary=result.get(
                "allocation_summary", []
            ),

            total_resources_required=result.get(
                "total_resources_required", 0
            ),
            total_resources_allocated=result.get(
                "total_resources_allocated", 0
            ),
            total_unfilled=result.get("total_unfilled", 0),
            staffing_status=result.get("staffing_status"),

            final_report=result.get("final_report")
        )

    except Exception as exc:
        logger.error(
            "RMG query execution failed. Error type: %s",
            type(exc).__name__
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to process your request at this time."
        ) from None
