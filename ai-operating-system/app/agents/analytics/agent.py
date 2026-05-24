from sqlalchemy import func, select
from app.agents.base import AgentContext, AgentResult, BaseAgent
from app.database.session import AsyncSessionLocal
from app.models.entities import TaskRun


class AnalyticsAgent(BaseAgent):
    name = "analytics"
    description = "Monitors workflows, logs, failures, and performance metrics."

    async def can_handle(self, command: str) -> bool:
        return any(word in command.lower() for word in ["analytics", "metrics", "logs", "failures", "dashboard"])

    async def run(self, command: str, context: AgentContext) -> AgentResult:
        async with AsyncSessionLocal() as db:
            rows = (await db.execute(select(TaskRun.status, func.count(TaskRun.id)).group_by(TaskRun.status))).all()
        return AgentResult(agent=self.name, success=True, message="Workflow metrics generated.", data={"status_counts": dict(rows)})

