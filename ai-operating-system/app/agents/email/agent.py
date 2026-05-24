from app.agents.base import AgentContext, AgentResult, BaseAgent


class EmailAgent(BaseAgent):
    name = "email"
    description = "Classifies inbox requests, drafts replies, and detects interview invitations."

    async def can_handle(self, command: str) -> bool:
        return any(word in command.lower() for word in ["email", "inbox", "reply", "interview invitation"])

    async def run(self, command: str, context: AgentContext) -> AgentResult:
        return AgentResult(
            agent=self.name,
            success=True,
            message="Email provider is disabled until OAuth credentials are configured.",
            data={"next_steps": ["Set EMAIL_PROVIDER", "Add provider OAuth credentials", "Enable read/send scopes"]},
        )

