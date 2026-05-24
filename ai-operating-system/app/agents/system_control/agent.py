import platform
import shutil
import subprocess
from app.agents.base import AgentContext, AgentResult, BaseAgent
from app.config.settings import get_settings


APP_COMMANDS: dict[str, dict[str, list[str]]] = {
    "chrome": {"windows": ["cmd", "/c", "start", "chrome"], "darwin": ["open", "-a", "Google Chrome"], "linux": ["google-chrome"]},
    "code": {"windows": ["cmd", "/c", "start", "Code"], "darwin": ["open", "-a", "Visual Studio Code"], "linux": ["code"]},
    "spotify": {"windows": ["cmd", "/c", "start", "spotify"], "darwin": ["open", "-a", "Spotify"], "linux": ["spotify"]},
    "discord": {"windows": ["cmd", "/c", "start", "discord"], "darwin": ["open", "-a", "Discord"], "linux": ["discord"]},
    "notepad": {"windows": ["notepad.exe"], "darwin": ["open", "-a", "TextEdit"], "linux": ["gedit"]},
}


class SystemControlAgent(BaseAgent):
    name = "system_control"
    description = "Launches allowlisted desktop applications and handles safe OS commands."

    async def can_handle(self, command: str) -> bool:
        lowered = command.lower()
        if any(word in lowered for word in ["youtube", "search", "website"]):
            return False
        return any(word in lowered for word in ["open ", "launch ", "start ", "close ", "create a folder", "folder named"])

    async def run(self, command: str, context: AgentContext) -> AgentResult:
        lowered = command.lower()
        settings = get_settings()
        for app_name in settings.allowed_app_set:
            if app_name in lowered and app_name in APP_COMMANDS:
                system = platform.system().lower()
                cmd = APP_COMMANDS[app_name].get(system)
                if not cmd:
                    return AgentResult(agent=self.name, success=False, message=f"{app_name} is not configured on {system}")
                if system == "linux" and shutil.which(cmd[0]) is None:
                    return AgentResult(agent=self.name, success=False, message=f"{cmd[0]} is not installed or not on PATH")
                subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return AgentResult(agent=self.name, success=True, message=f"Launched {app_name}", data={"command": cmd})
        return AgentResult(agent=self.name, success=False, message="No allowlisted application was found in the command.")
