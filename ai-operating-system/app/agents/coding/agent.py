from app.agents.base import AgentContext, AgentResult, BaseAgent
from app.services.llm import llm_service


class CodingAgent(BaseAgent):
    name = "coding"
    description = "Generates, debugs, explains, tests, and optimizes code."

    async def can_handle(self, command: str) -> bool:
        return any(word in command.lower() for word in ["code", "debug", "api", "test", "function", "project", "error"])

    async def run(self, command: str, context: AgentContext) -> AgentResult:
        answer = await llm_service.complete(f"Act as a senior coding agent and respond with actionable engineering steps:\n{command}")
        return AgentResult(agent=self.name, success=True, message="Coding analysis generated.", data={"answer": answer})

