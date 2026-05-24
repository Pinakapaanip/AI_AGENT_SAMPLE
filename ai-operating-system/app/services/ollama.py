import subprocess
import httpx
from app.config.settings import get_settings


async def ollama_status() -> dict:
    settings = get_settings()
    try:
        async with httpx.AsyncClient(timeout=3) as client:
            response = await client.get(f"{settings.ollama_base_url}/api/tags")
            response.raise_for_status()
            models = [item.get("name", "") for item in response.json().get("models", [])]
            return {"running": True, "model": settings.ollama_model, "models": models}
    except httpx.HTTPError:
        return {"running": False, "model": settings.ollama_model, "models": []}


def start_ollama_server() -> bool:
    try:
        subprocess.Popen(["ollama", "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except OSError:
        return False
