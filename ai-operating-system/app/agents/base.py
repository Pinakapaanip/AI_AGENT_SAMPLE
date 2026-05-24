from abc import ABC, abstractmethod
from pydantic import BaseModel, Field


class AgentContext(BaseModel):
    task_id: int | None = None
    user_id: str = "local-user"
    require_approval: bool = True
    metadata: dict = Field(default_factory=dict)


class AgentResult(BaseModel):
    agent: str
    success: bool
    message: str
    data: dict = Field(default_factory=dict)
    requires_approval: bool = False


class BaseAgent(ABC):
    name: str
    description: str

    @abstractmethod
    async def can_handle(self, command: str) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def run(self, command: str, context: AgentContext) -> AgentResult:
        raise NotImplementedError

