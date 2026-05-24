import httpx
from app.config.settings import get_settings


class LLMService:
    def __init__(self) -> None:
        self.settings = get_settings()

    async def complete(self, prompt: str, system: str = "You are a careful AI operating-system agent.") -> str:
        return await self._ollama(prompt, system)

    async def _ollama(self, prompt: str, system: str) -> str:
        payload = {"model": self.settings.ollama_model, "prompt": f"{system}\n\n{prompt}", "stream": False}
        try:
            async with httpx.AsyncClient(timeout=45) as client:
                response = await client.post(f"{self.settings.ollama_base_url}/api/generate", json=payload)
                response.raise_for_status()
                return response.json().get("response", "")
        except httpx.HTTPError:
            return (
                "I am running in local-only mode, but Ollama is not reachable yet. "
                "Start Ollama and run `ollama pull llama3.1`, then try again."
            )


llm_service = LLMService()
