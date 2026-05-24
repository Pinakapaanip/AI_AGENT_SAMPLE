from datetime import datetime
from pydantic import BaseModel, Field


class CommandRequest(BaseModel):
    command: str = Field(min_length=2, examples=["Open Chrome and search YouTube for LangGraph tutorials"])
    require_approval: bool = True


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    conversation_id: str = "local"


class ChatResponse(BaseModel):
    reply: str
    status: str
    task_id: int | None = None
    actions: list[str] = Field(default_factory=list)
    results: list[dict] = Field(default_factory=list)


class TaskRunRead(BaseModel):
    id: int
    command: str
    status: str
    plan: list[dict]
    result: dict
    error: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ApprovalRequest(BaseModel):
    approved: bool
    reason: str | None = None


class TaskApprovalRead(BaseModel):
    task_id: int
    status: str
    reason: str | None = None


class MemoryWrite(BaseModel):
    namespace: str = "default"
    text: str
    metadata: dict = Field(default_factory=dict)


class MemorySearch(BaseModel):
    namespace: str = "default"
    query: str
    limit: int = 5
