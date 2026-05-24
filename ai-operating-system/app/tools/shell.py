import asyncio
import platform
import shlex
from pathlib import Path
from app.config.settings import get_settings
from app.services.security import requires_approval


class ShellTool:
    def __init__(self) -> None:
        self.settings = get_settings()

    async def run(self, command: str, require_approval: bool = True) -> dict:
        if requires_approval(command) and require_approval:
            return {"status": "approval_required", "command": command}
        cwd = self.settings.sandbox_root.resolve()
        cwd.mkdir(parents=True, exist_ok=True)
        shell = platform.system().lower() == "windows"
        proc = await asyncio.create_subprocess_shell(
            command if shell else " ".join(shlex.quote(part) for part in shlex.split(command)),
            cwd=str(cwd),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=120)
        return {
            "status": "completed" if proc.returncode == 0 else "failed",
            "returncode": proc.returncode,
            "stdout": stdout.decode(errors="replace")[-8000:],
            "stderr": stderr.decode(errors="replace")[-8000:],
        }

