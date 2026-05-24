import asyncio
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.agents.orchestrator.agent import orchestrator
from app.database.session import get_db
from app.models.entities import MemoryRecord, TaskRun
from app.schemas.api import ApprovalRequest, ChatRequest, ChatResponse, CommandRequest, MemorySearch, MemoryWrite, TaskApprovalRead, TaskRunRead
from app.services.chat import handle_chat
from app.services.events import event_bus
from app.services.export import export_applications_xlsx
from app.services.ollama import ollama_status, start_ollama_server
from app.services.security import require_api_token
from app.vectorstore.memory_store import memory_store

router = APIRouter(prefix="/api", dependencies=[Depends(require_api_token)])


@router.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest) -> ChatResponse:
    return await handle_chat(payload.message, payload.conversation_id)


@router.post("/commands")
async def run_command(payload: CommandRequest) -> dict:
    task = await orchestrator.create_task(payload.command)
    asyncio.create_task(orchestrator.execute(task.id, require_approval=payload.require_approval))
    return {"task_id": task.id, "status": "queued"}


@router.post("/commands/sync")
async def run_command_sync(payload: CommandRequest) -> dict:
    task = await orchestrator.create_task(payload.command)
    return await orchestrator.execute(task.id, require_approval=payload.require_approval)


@router.get("/tasks", response_model=list[TaskRunRead])
async def list_tasks() -> list:
    return await orchestrator.list_tasks()


@router.post("/tasks/{task_id}/approval", response_model=TaskApprovalRead)
async def approve_task(task_id: int, payload: ApprovalRequest, db: AsyncSession = Depends(get_db)) -> TaskApprovalRead:
    task = await db.get(TaskRun, task_id)
    if task is None:
        return TaskApprovalRead(task_id=task_id, status="not_found", reason=payload.reason)
    task.status = "approved" if payload.approved else "rejected"
    task.result = {**(task.result or {}), "approval": {"approved": payload.approved, "reason": payload.reason}}
    await db.commit()
    await event_bus.publish("tasks", {"task_id": task_id, "status": task.status})
    return TaskApprovalRead(task_id=task_id, status=task.status, reason=payload.reason)


@router.post("/memory")
async def write_memory(payload: MemoryWrite, db: AsyncSession = Depends(get_db)) -> dict:
    record = MemoryRecord(namespace=payload.namespace, text=payload.text, metadata_json=payload.metadata)
    db.add(record)
    await db.commit()
    await db.refresh(record)
    return {"id": record.id}


@router.post("/memory/search")
async def search_memory(payload: MemorySearch) -> dict:
    hits = await memory_store.search(payload.namespace, payload.query, payload.limit)
    return {"items": [hit.__dict__ for hit in hits]}


@router.get("/health")
async def health() -> dict:
    return {"status": "ok", "mode": "local", "ai": "ollama", "ollama": await ollama_status()}


@router.get("/local-ai/status")
async def local_ai_status() -> dict:
    return await ollama_status()


@router.post("/local-ai/start")
async def start_local_ai() -> dict:
    started = start_ollama_server()
    return {"started": started, "status": await ollama_status()}


@router.get("/exports/applications.xlsx")
async def export_applications() -> FileResponse:
    path = await export_applications_xlsx()
    return FileResponse(path, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", filename=path.name)


@router.websocket("/ws/tasks")
async def task_events(websocket: WebSocket) -> None:
    await websocket.accept()
    try:
        async for event in event_bus.subscribe("tasks"):
            await websocket.send_json(event)
    except WebSocketDisconnect:
        return
