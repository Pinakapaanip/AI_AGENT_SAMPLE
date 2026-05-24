from pathlib import Path
from app.agents.base import AgentContext, AgentResult, BaseAgent
from app.services.llm import llm_service


class DocumentAgent(BaseAgent):
    name = "document"
    description = "Reads documents, extracts text, summarizes, and answers questions."

    async def can_handle(self, command: str) -> bool:
        return any(word in command.lower() for word in ["pdf", "docx", "document", "ocr", "summarize this"])

    async def run(self, command: str, context: AgentContext) -> AgentResult:
        path_value = context.metadata.get("file_path")
        if path_value and Path(path_value).exists():
            text = Path(path_value).read_text(errors="ignore")[:12000]
            summary = await llm_service.complete(f"Summarize this document:\n{text}")
            return AgentResult(agent=self.name, success=True, message="Document summarized.", data={"summary": summary})
        return AgentResult(agent=self.name, success=False, message="Attach or provide a readable document path.")

