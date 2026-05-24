from sqlalchemy import select
from app.agents.base import AgentContext, AgentResult, BaseAgent
from app.database.session import AsyncSessionLocal
from app.models.entities import MemoryRecord


class MemoryAgent(BaseAgent):
    name = "memory"
    description = "Stores and retrieves semantic workflow memory."

    async def can_handle(self, command: str) -> bool:
        return any(word in command.lower() for word in ["remember", "memory", "history", "recall"])

    async def run(self, command: str, context: AgentContext) -> AgentResult:
        async with AsyncSessionLocal() as db:
            if "remember" in command.lower():
                record = MemoryRecord(namespace="user", text=command, metadata_json=context.metadata)
                db.add(record)
                await db.commit()
                return AgentResult(agent=self.name, success=True, message="Saved memory.", data={"id": record.id})
            rows = (await db.execute(select(MemoryRecord).order_by(MemoryRecord.created_at.desc()).limit(10))).scalars().all()
            return AgentResult(agent=self.name, success=True, message="Retrieved recent memories.", data={"items": [r.text for r in rows]})

