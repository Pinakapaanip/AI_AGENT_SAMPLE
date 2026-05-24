from pathlib import Path
from app.agents.desktop.agent import DesktopFileSystemAgent


def test_copy_for_workflow_creates_copy(tmp_path: Path) -> None:
    source = tmp_path / "resume.pdf"
    source.write_text("resume")
    target = DesktopFileSystemAgent().copy_for_workflow(source, tmp_path / "out")
    assert target.exists()
    assert source.exists()
    assert target.read_text() == "resume"

