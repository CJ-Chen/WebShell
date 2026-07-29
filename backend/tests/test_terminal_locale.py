from __future__ import annotations

from dataclasses import dataclass

import pytest

from app.services.terminal_capabilities import detect_utf8_locale


@dataclass
class FakeResult:
    exit_status: int
    stdout: str = ""


class FakeConnection:
    def __init__(self, result: FakeResult) -> None:
        self.result = result
        self.commands: list[str] = []

    async def run(self, command: str, check: bool = False) -> FakeResult:
        self.commands.append(command)
        assert check is False
        return self.result


@pytest.mark.asyncio
async def test_detect_utf8_locale_prefers_available_utf8_locale() -> None:
    connection = FakeConnection(FakeResult(0, "C\nC.UTF-8\nen_US.UTF-8\n"))

    assert await detect_utf8_locale(connection) == "en_US.UTF-8"


@pytest.mark.asyncio
async def test_detect_utf8_locale_accepts_c_utf8_fallback() -> None:
    connection = FakeConnection(FakeResult(0, "C\nC.UTF-8\n"))

    assert await detect_utf8_locale(connection) == "C.UTF-8"


@pytest.mark.asyncio
async def test_detect_utf8_locale_returns_none_without_utf8_locale() -> None:
    connection = FakeConnection(FakeResult(0, "C\nPOSIX\n"))

    assert await detect_utf8_locale(connection) is None
