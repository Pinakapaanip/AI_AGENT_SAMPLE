import platform
import subprocess
import webbrowser
from pathlib import Path
from app.agents.base import AgentContext, AgentResult, BaseAgent


class BrowserAutomationAgent(BaseAgent):
    name = "browser"
    description = "Automates browser navigation with Playwright and conservative human-like pacing."

    async def can_handle(self, command: str) -> bool:
        return any(word in command.lower() for word in ["browser", "chrome", "youtube", "search", "website", "linkedin", "indeed"])

    async def run(self, command: str, context: AgentContext) -> AgentResult:
        target = "https://www.google.com/search?q=" + command.replace(" ", "+")
        if "youtube" in command.lower():
            query = command.lower().split("youtube", 1)[-1].replace("for", "").strip() or command
            target = "https://www.youtube.com/results?search_query=" + query.replace(" ", "+")
        self._open_url(target)
        return AgentResult(agent=self.name, success=True, message=f"Opened browser and kept it open: {target}", data={"url": target})

    def _open_url(self, url: str) -> None:
        system = platform.system().lower()
        if system == "windows":
            chrome = self._windows_chrome_path()
            if chrome:
                subprocess.Popen([str(chrome), url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                subprocess.Popen(["cmd", "/c", "start", "", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return
        if system == "darwin":
            subprocess.Popen(["open", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return
        webbrowser.open(url)

    def _windows_chrome_path(self) -> Path | None:
        candidates = [
            Path("C:/Program Files/Google/Chrome/Application/chrome.exe"),
            Path("C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"),
            Path.home() / "AppData/Local/Google/Chrome/Application/chrome.exe",
        ]
        return next((path for path in candidates if path.exists()), None)
