from app.agents.base import AgentContext, AgentResult, BaseAgent
from app.agents.desktop.agent import DesktopFileSystemAgent
from app.services.llm import llm_service


class JobApplicationAgent(BaseAgent):
    name = "jobs"
    description = "Finds, scores, drafts, and tracks job applications with approval before submission."

    async def can_handle(self, command: str) -> bool:
        return any(word in command.lower() for word in ["job", "internship", "apply", "linkedin", "indeed", "naukri", "wellfound"])

    async def run(self, command: str, context: AgentContext) -> AgentResult:
        resume = DesktopFileSystemAgent().find_latest_resume()
        plan = await llm_service.complete(
            "Build a safe job-application plan. Include search queries, scoring criteria, resume tailoring notes, "
            f"and approval checkpoints. User request: {command}"
        )
        return AgentResult(
            agent=self.name,
            success=True,
            message="Prepared job application workflow. Submission requires approval.",
            requires_approval=True,
            data={"resume": str(resume) if resume else None, "plan": plan},
        )

