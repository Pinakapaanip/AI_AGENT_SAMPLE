from app.agents.base import AgentContext, AgentResult, BaseAgent
from app.services.llm import llm_service


class ContentAgent(BaseAgent):
    name = "content"
    description = "Creates LinkedIn posts, blogs, captions, and technical writing."

    async def can_handle(self, command: str) -> bool:
        return any(word in command.lower() for word in ["post", "blog", "caption", "article", "write"])

    async def run(self, command: str, context: AgentContext) -> AgentResult:
        draft = await llm_service.complete(f"Create polished content for this request:\n{command}")
        return AgentResult(agent=self.name, success=True, message="Content draft generated.", data={"draft": draft})

