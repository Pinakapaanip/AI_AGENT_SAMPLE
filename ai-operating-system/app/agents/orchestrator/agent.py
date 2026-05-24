from sqlalchemy import select
from app.agents.analytics.agent import AnalyticsAgent
from app.agents.base import AgentContext, AgentResult, BaseAgent
from app.agents.browser.agent import BrowserAutomationAgent
from app.agents.calendar.agent import CalendarAgent
from app.agents.coding.agent import CodingAgent
from app.agents.content.agent import ContentAgent
from app.agents.desktop.agent import DesktopFileSystemAgent
from app.agents.document.agent import DocumentAgent
from app.agents.email.agent import EmailAgent
from app.agents.jobs.agent import JobApplicationAgent
from app.agents.memory.agent import MemoryAgent
from app.agents.research.agent import ResearchAgent
from app.agents.system_control.agent import SystemControlAgent
from app.agents.voice.agent import VoiceAssistantAgent
from app.database.session import AsyncSessionLocal
from app.models.entities import TaskRun
from app.services.events import event_bus
from app.services.langgraph_runtime import graph_runtime
from app.services.retry import retry_async
from app.utils.logging import get_logger

logger = get_logger(__name__)


class OrchestratorAgent:
    def __init__(self) -> None:
        self.agents: list[BaseAgent] = [
            JobApplicationAgent(),
            SystemControlAgent(),
            BrowserAutomationAgent(),
            DesktopFileSystemAgent(),
            ResearchAgent(),
            EmailAgent(),
            CalendarAgent(),
            MemoryAgent(),
            DocumentAgent(),
            CodingAgent(),
            ContentAgent(),
            AnalyticsAgent(),
            VoiceAssistantAgent(),
        ]

    async def create_task(self, command: str) -> TaskRun:
        async with AsyncSessionLocal() as db:
            task = TaskRun(command=command, status="queued")
            db.add(task)
            await db.commit()
            await db.refresh(task)
            return task

    async def execute(self, task_id: int, require_approval: bool = True) -> dict:
        async with AsyncSessionLocal() as db:
            task = await db.get(TaskRun, task_id)
            if task is None:
                raise ValueError(f"Task {task_id} was not found")
            task.status = "running"
            await db.commit()

        await event_bus.publish("tasks", {"task_id": task_id, "status": "running"})
        command = task.command
        selected = [agent for agent in self.agents if await agent.can_handle(command)]
        if "remember" in command.lower():
            selected = sorted(selected, key=lambda agent: 0 if agent.name == "memory" else 1)
        if not selected:
            selected = [ResearchAgent()]
        plan = graph_runtime.build_linear_plan([{"agent": agent.name, "description": agent.description} for agent in selected])
        results: list[dict] = []
        status = "completed"
        error = None
        try:
            for agent in selected:
                context = AgentContext(task_id=task_id, require_approval=require_approval)
                result = await retry_async(lambda agent=agent: agent.run(command, context), attempts=2)
                results.append(result.model_dump())
                await event_bus.publish("tasks", {"task_id": task_id, "agent": agent.name, "result": result.model_dump()})
                if result.requires_approval and require_approval:
                    status = "awaiting_approval"
                    break
                if not result.success:
                    status = "partial_failure"
        except Exception as exc:
            logger.exception("Task failed")
            status = "failed"
            error = str(exc)
        async with AsyncSessionLocal() as db:
            task = await db.get(TaskRun, task_id)
            assert task is not None
            task.status = status
            task.plan = plan
            task.result = {"results": results}
            task.error = error
            await db.commit()
        await event_bus.publish("tasks", {"task_id": task_id, "status": status, "error": error})
        return {"task_id": task_id, "status": status, "plan": plan, "results": results, "error": error}

    async def list_tasks(self) -> list[TaskRun]:
        async with AsyncSessionLocal() as db:
            return list((await db.execute(select(TaskRun).order_by(TaskRun.created_at.desc()).limit(50))).scalars().all())


orchestrator = OrchestratorAgent()
