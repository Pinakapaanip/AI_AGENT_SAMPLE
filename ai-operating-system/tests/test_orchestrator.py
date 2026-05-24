import pytest
from app.agents.orchestrator.agent import OrchestratorAgent


@pytest.mark.asyncio
async def test_orchestrator_selects_research_for_unknown_command() -> None:
    orchestrator = OrchestratorAgent()
    selected = [agent.name for agent in orchestrator.agents if await agent.can_handle("research AI agents")]
    assert "research" in selected

