from app.services.security import requires_approval


def test_dangerous_shell_requires_approval() -> None:
    assert requires_approval("rm -rf /tmp/example")


def test_safe_command_does_not_require_approval() -> None:
    assert not requires_approval("echo hello")

