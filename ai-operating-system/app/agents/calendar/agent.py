from app.agents.base import AgentContext, AgentResult, BaseAgent


class CalendarAgent(BaseAgent):
    name = "calendar"
    description = "Schedules meetings, interview slots, reminders, and calendar syncs."

    async def can_handle(self, command: str) -> bool:
        return any(word in command.lower() for word in ["calendar", "schedule", "meeting", "interview", "reminder"])

    async def run(self, command: str, context: AgentContext) -> AgentResult:
        return AgentResult(agent=self.name, success=True, message="Calendar draft created. External sync requires provider credentials.", data={"command": command})

