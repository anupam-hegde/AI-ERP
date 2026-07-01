from pydantic import BaseModel, Field
from typing import Optional


class ChatRequest(BaseModel):
    message: str = Field(..., description="Natural language user message", example="Show my attendance for this month.")
    student_id: str = Field(default="STU101", description="Student ID for context", example="STU101")


class ERPResponse(BaseModel):
    intent: str = Field(..., description="Detected intent category (e.g., Attendance, Marks, Fees, Homework, Timetable, Performance Analytics, Study Planner, Progress Report, General, Error)")
    response: str = Field(..., description="Natural language answer synthesized by the AI assistant")
    status: str = Field(..., description="Evaluation status (Excellent, Good, Pending, Needs Improvement, Error)")
    plan: list[str] = Field(default_factory=list, description="Step-by-step execution plan the agent followed")


class ChatHistoryResponse(BaseModel):
    id: int
    student_id: str
    message: str
    intent: str
    response: str
    status: str
    plan: Optional[str] = Field(default="[]", description="JSON-encoded list of plan steps")
    created_at: Optional[str] = Field(default=None, description="UTC timestamp of the conversation turn")