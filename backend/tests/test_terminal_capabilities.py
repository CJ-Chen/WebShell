from __future__ import annotations

from dataclasses import dataclass

import pytest

from app.services.terminal_capabilities import detect_tmux_command, forget_tmux_command


@dataclass
class FakeResult:
    exit_status: int
    stdout: str = ""


class FakeConnection:
    def __init__(self, *results: FakeResult) -> None:
        self.results = list(results)
        self.commands: list[str] = []

    async def run(self, command: str, check: bool = False) -> FakeResult:
        self.commands.append(command)
        assert check is False
        if not self.results:
            raise AssertionError("unexpected extra command")
        return self.results.pop(0)


@pytest.mark.asyncio
async def test_detect_tmux_command_does_not_cache_misses() -> None:
    target_id = "target-miss-then-hit"
    forget_tmux_command(target_id)

    miss = FakeConnection(FakeResult(1))
    assert await detect_tmux_command(miss, target_id) is None

    hit = FakeConnection(FakeResult(0, "/snap/bin/tmux\n"))
    assert await detect_tmux_command(hit, target_id) == "/snap/bin/tmux"
    assert len(hit.commands) == 1


@pytest.mark.asyncio
async def test_detect_tmux_command_uses_cached_hit() -> None:
    target_id = "target-hit-cache"
    forget_tmux_command(target_id)

    first = FakeConnection(FakeResult(0, "/usr/local/bin/tmux\n"))
    assert await detect_tmux_command(first, target_id) == "/usr/local/bin/tmux"

    second = FakeConnection()
    assert await detect_tmux_command(second, target_id) == "/usr/local/bin/tmux"
    assert second.commands == []


@pytest.mark.asyncio
async def test_detect_tmux_command_checks_login_shell_path() -> None:
    target_id = "target-login-shell"
    forget_tmux_command(target_id)

    connection = FakeConnection(FakeResult(0, "/home/researcher/bin/tmux\n"))
    assert await detect_tmux_command(connection, target_id) == "/home/researcher/bin/tmux"
    assert "$shell" in connection.commands[0]
    assert "command -v tmux" in connection.commands[0]
