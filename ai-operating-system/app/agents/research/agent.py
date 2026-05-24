from app.agents.base import AgentContext, AgentResult, BaseAgent
from app.services.llm import llm_service


class ResearchAgent(BaseAgent):
    name = "research"
    description = "Researches and summarizes topics using configured LLM/search providers."

    async def can_handle(self, command: str) -> bool:
        return any(word in command.lower() for word in ["research", "summarize", "compare", "latest", "trend", "report"])

    async def run(self, command: str, context: AgentContext) -> AgentResult:
        summary = await llm_service.complete(f"Create a concise research brief for this request:\n{command}")
        return AgentResult(agent=self.name, success=True, message="Research brief generated.", data={"summary": summary})

