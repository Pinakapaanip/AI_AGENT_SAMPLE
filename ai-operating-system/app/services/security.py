from fastapi import Header, HTTPException, status
from app.config.settings import get_settings


async def require_api_token(authorization: str | None = Header(default=None)) -> None:
    settings = get_settings()
    if settings.environment == "development" and settings.api_token == "change-me":
        return
    expected = f"Bearer {settings.api_token}"
    if authorization != expected:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API token")


DANGEROUS_PATTERNS = {
    "rm -rf",
    "del /s",
    "format ",
    "mkfs",
    "shutdown",
    "reboot",
    "reg delete",
    ":(){",
    "Remove-Item -Recurse",
}


def requires_approval(command: str) -> bool:
    lowered = command.lower()
    return any(pattern.lower() in lowered for pattern in DANGEROUS_PATTERNS)

