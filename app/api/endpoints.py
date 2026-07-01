import sqlite3
import logging
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Request, Query, HTTPException

from app.models.schemas import ChatRequest, ERPResponse, ChatHistoryResponse
from app.agents.erp_agent import ERPAgent

DB_PATH = Path(__file__).resolve().parent.parent.parent / "mock_data" / "school_erp.db"

router = APIRouter(prefix="/api/v1", tags=["ERP Chat"])
_agent = ERPAgent()
logger = logging.getLogger("erp_logger")


# ── Persistence helpers ───────────────────────────────────────────────────────

def _ensure_chat_history_table(cursor: sqlite3.Cursor) -> None:
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS chat_history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id  TEXT    NOT NULL,
            message     TEXT    NOT NULL,
            intent      TEXT    NOT NULL,
            response    TEXT    NOT NULL,
            status      TEXT    NOT NULL,
            plan        TEXT    NOT NULL DEFAULT '[]',
            created_at  TEXT    NOT NULL
        )
        """
    )


def _persist_chat(
    student_id: str,
    message: str,
    intent: str,
    response: str,
    status: str,
    plan: list[str],
) -> None:
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        _ensure_chat_history_table(cursor)
        import json as _json
        cursor.execute(
            """
            INSERT INTO chat_history (student_id, message, intent, response, status, plan, created_at)
            VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
            """,
            (student_id, message, intent, response, status, _json.dumps(plan)),
        )
        conn.commit()
    except Exception as e:
        logger.warning(f"Failed to persist chat history: {e}")
    finally:
        conn.close()


def _fetch_history(student_id: str, limit: int = 50) -> list[ChatHistoryResponse]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        cursor = conn.cursor()
        _ensure_chat_history_table(cursor)
        conn.commit()
        cursor.execute(
            """
            SELECT id, student_id, message, intent, response, status, plan, created_at
            FROM chat_history
            WHERE student_id = ?
            ORDER BY id ASC
            LIMIT ?
            """,
            (student_id, limit),
        )
        rows = cursor.fetchall()
        return [
            ChatHistoryResponse(
                id=row["id"],
                student_id=row["student_id"],
                message=row["message"],
                intent=row["intent"],
                response=row["response"],
                status=row["status"],
                plan=row["plan"],
                created_at=row["created_at"],
            )
            for row in rows
        ]
    except Exception as e:
        logger.warning(f"Failed to fetch chat history: {e}")
        return []
    finally:
        conn.close()


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.post("/chat", response_model=ERPResponse, summary="Send a natural language query to the AI ERP Assistant")
async def chat(request: Request, payload: ChatRequest):
    """
    **POST /chat** — Send a natural-language message to the AI School ERP Assistant.

    The assistant will:
    1. Identify the intent from your message
    2. Select the appropriate ERP tool(s)
    3. Fetch data from the school database
    4. Return a structured, AI-synthesized response

    Supports multi-step queries, conversation context, and offline fallback.
    """
    if not payload.message or not payload.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    try:
        response = await _agent.execute(payload.message, payload.student_id)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Agent execution error: {e}", exc_info=True)
        response = ERPResponse(
            intent="Error",
            response=f"The assistant encountered an internal error. Please try again. ({type(e).__name__})",
            status="Error",
            plan=["Exception intercepted during agent execution"],
        )

    # Inject metadata for the logging middleware
    request.state.user_query = payload.message
    request.state.intent = response.intent
    request.state.selected_tool = ", ".join(response.plan[:2]) if response.plan else ""
    request.state.response_snippet = response.response

    # Persist to DB
    _persist_chat(
        student_id=payload.student_id,
        message=payload.message,
        intent=response.intent,
        response=response.response,
        status=response.status,
        plan=response.plan,
    )

    return response


@router.get(
    "/chat/history",
    response_model=list[ChatHistoryResponse],
    summary="Retrieve previous chat conversations for a student",
)
async def chat_history(
    student_id: Optional[str] = Query(default="STU101", description="Student ID to retrieve history for"),
    limit: int = Query(default=50, ge=1, le=200, description="Maximum number of records to return"),
):
    """
    **GET /chat/history** — Retrieve previous AI assistant conversations for a student.

    Returns chronologically ordered conversation history stored in the database.
    """
    return _fetch_history(student_id, limit)