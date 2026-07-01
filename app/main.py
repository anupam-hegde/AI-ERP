import time
import json
import logging
from pathlib import Path
from datetime import datetime
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse

from app.api.endpoints import router as api_router

LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / "app.log"

logger = logging.getLogger("erp_logger")
logger.setLevel(logging.INFO)

# File handler – structured log lines
file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
file_handler.setFormatter(logging.Formatter("%(message)s"))
logger.addHandler(file_handler)

# Console handler – human readable
console_handler = logging.StreamHandler()
console_handler.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
logger.addHandler(console_handler)

app = FastAPI(
    title="AI School ERP Assistant",
    version="2.0.0",
    description=(
        "Agentic AI-powered School ERP Assistant. Supports natural language queries for "
        "attendance, marks, fees, homework, timetable, academic analytics, study planning, "
        "and parent progress reports. Multi-step tool execution, conversation memory, and "
        "intelligent offline fallback included."
    ),
    contact={"name": "AI ERP Assistant", "email": "support@schoolerp.ai"},
    license_info={"name": "MIT"},
)

# ── Include routers ──────────────────────────────────────────────────────────
# The assignment specifies both POST /chat and GET /chat/history
# We expose them at root AND under /api/v1/ for full compatibility.
app.include_router(api_router)                                   # /api/v1/chat, /api/v1/chat/history
app.include_router(api_router, prefix="", tags=["Root Routes"]) # /chat, /chat/history (root-level)


# ── Logging Middleware ───────────────────────────────────────────────────────

class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        elapsed = round((time.time() - start_time) * 1000, 2)

        user_query   = getattr(request.state, "user_query",   "")
        intent       = getattr(request.state, "intent",       "")
        selected_tool = getattr(request.state, "selected_tool", "")
        response_snippet = getattr(request.state, "response_snippet", "")
        status_code  = response.status_code if response else ""

        timestamp = datetime.utcnow().isoformat() + "Z"

        log_record = {
            "timestamp":        timestamp,
            "user_query":       user_query,
            "identified_intent": intent,
            "selected_tool":    selected_tool,
            "execution_time_ms": elapsed,
            "response_status":  status_code,
            "response_snippet": response_snippet[:120] if response_snippet else "",
        }

        logger.info(json.dumps(log_record, ensure_ascii=False))
        return response


app.add_middleware(LoggingMiddleware)


# ── Global Exception Handlers ────────────────────────────────────────────────

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "intent": "Error",
            "response": exc.detail,
            "status": "Error",
            "plan": ["Request validation failed"],
        },
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "intent": "Error",
            "response": "An unexpected internal error occurred. Please try again later.",
            "status": "Error",
            "plan": ["Unhandled exception intercepted"],
        },
    )


# ── Health Check ─────────────────────────────────────────────────────────────

@app.get("/", tags=["Health"])
async def root():
    return {
        "service": "AI School ERP Assistant",
        "version": "2.0.0",
        "status": "running",
        "api_version": "v2",
        "endpoints": {
            "chat": "POST /chat",
            "history": "GET /chat/history",
            "docs": "GET /docs",
        },
    }


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat() + "Z"}
