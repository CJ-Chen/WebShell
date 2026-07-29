from __future__ import annotations

import time
from typing import Dict, Tuple, cast


TMUX_DETECTION_CACHE_SECONDS = 300
_tmux_detection_cache: Dict[str, Tuple[float, str | None]] = {}
_CACHE_MISS = object()


def _cached_tmux_command(target_id: str) -> str | None | object:
    cached = _tmux_detection_cache.get(target_id)
    if not cached:
        return _CACHE_MISS
    expires_at, command = cached
    if expires_at <= time.monotonic():
        _tmux_detection_cache.pop(target_id, None)
        return _CACHE_MISS
    return command


def _remember_tmux_command(target_id: str, command: str) -> None:
    _tmux_detection_cache[target_id] = (
        time.monotonic() + TMUX_DETECTION_CACHE_SECONDS,
        command,
    )


def forget_tmux_command(target_id: str) -> None:
    _tmux_detection_cache.pop(target_id, None)


async def detect_utf8_locale(connection) -> str | None:
    result = await connection.run("locale -a 2>/dev/null", check=False)
    if result.exit_status != 0:
        return None
    locales = {line.strip() for line in result.stdout.splitlines() if line.strip()}
    normalized = {locale.lower().replace("-", "").replace("_", ""): locale for locale in locales}
    for candidate in ("en_US.UTF-8", "C.UTF-8", "UTF-8"):
        key = candidate.lower().replace("-", "").replace("_", "")
        if key in normalized:
            return normalized[key]
    return next((locale for locale in locales if "utf8" in locale.lower().replace("-", "")), None)


async def detect_tmux_command(connection, target_id: str) -> str | None:
    cached = _cached_tmux_command(target_id)
    if cached is not _CACHE_MISS:
        return cast(str | None, cached)
    result = await connection.run(
        "command -v tmux || "
        "for candidate in "
        "$HOME/bin/tmux $HOME/.local/bin/tmux "
        "/opt/homebrew/bin/tmux /usr/local/bin/tmux /usr/bin/tmux /bin/tmux /snap/bin/tmux; do "
        "if [ -x \"$candidate\" ]; then printf '%s\\n' \"$candidate\"; exit 0; fi; "
        "done; "
        "shell=${SHELL:-}; "
        "if [ -z \"$shell\" ] && command -v getent >/dev/null 2>&1; then "
        "shell=$(getent passwd \"$(id -un)\" 2>/dev/null | cut -d: -f7); "
        "fi; "
        "if [ -x \"$shell\" ]; then exec \"$shell\" -lc 'command -v tmux'; fi; "
        "exit 1",
        check=False,
    )
    command = result.stdout.strip().splitlines()[0] if result.exit_status == 0 and result.stdout.strip() else None
    if command:
        _remember_tmux_command(target_id, command)
    return command
