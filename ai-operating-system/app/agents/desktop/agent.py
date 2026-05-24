import shutil
from pathlib import Path
from app.agents.base import AgentContext, AgentResult, BaseAgent
from app.config.settings import get_settings


class DesktopFileSystemAgent(BaseAgent):
    name = "desktop_files"
    description = "Safely searches local files, detects resumes, and creates copies instead of mutating originals."

    async def can_handle(self, command: str) -> bool:
        return any(word in command.lower() for word in ["resume", "cv", "file", "folder", "document", "upload"])

    async def run(self, command: str, context: AgentContext) -> AgentResult:
        if "resume" in command.lower() or "cv" in command.lower():
            resume = self.find_latest_resume()
            if not resume:
                return AgentResult(agent=self.name, success=False, message="No resume or CV found in configured directories.")
            return AgentResult(agent=self.name, success=True, message=f"Latest resume found: {resume}", data={"path": str(resume)})
        return AgentResult(agent=self.name, success=True, message="File request acknowledged. Destructive operations require approval.")

    def find_latest_resume(self) -> Path | None:
        settings = get_settings()
        candidates: list[Path] = []
        for directory in settings.resume_paths:
            if directory.exists():
                for pattern in ("*.pdf", "*.docx"):
                    candidates.extend(path for path in directory.rglob(pattern) if any(key in path.name.lower() for key in ["resume", "cv", "profile"]))
        return max(candidates, key=lambda path: path.stat().st_mtime, default=None)

    def copy_for_workflow(self, source: Path, target_dir: Path) -> Path:
        target_dir.mkdir(parents=True, exist_ok=True)
        target = target_dir / source.name
        return Path(shutil.copy2(source, target))

