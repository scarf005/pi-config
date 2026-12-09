#!/usr/bin/env python3
"""Send lifecycle notifications for main sessions, never subagents."""

import json
import os
from pathlib import Path
import re
import subprocess
import sys


def short_path(path):
    """Abbreviate like fish prompt_pwd: ~ for home, one character per parent directory."""
    home = str(Path.home())
    if path == home or path.startswith(home + "/"):
        path = "~" + path[len(home):]
    *parents, last = path.split("/")
    return "/".join([*(re.match(r"\.?[^.]?", part).group() for part in parents), last])


def multiplexer_label():
    """Return session:tab of the zellij or tmux pane running this hook, or "" outside both."""
    def query(*command):
        return subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                              timeout=2, check=True).stdout
    try:
        if pane := os.environ.get("ZELLIJ_PANE_ID"):
            # Find the tab of this pane. The user can focus a different tab.
            panes = json.loads(query("zellij", "action", "list-panes", "--tab", "--json"))
            own = next(p for p in panes if not p["is_plugin"] and str(p["id"]) == pane)
            # Use the pane title for a tab that still has zellij's default name "Tab #N".
            tab = own["title"] if re.fullmatch(r"Tab #\d+", own["tab_name"]) else own["tab_name"]
            return f"{os.environ['ZELLIJ_SESSION_NAME']}:{tab}"
        if pane := os.environ.get("TMUX_PANE"):
            return query("tmux", "display-message", "-p", "-t", pane, "#S:#W").strip()
    except (OSError, subprocess.SubprocessError, ValueError, LookupError, StopIteration):
        pass
    return ""


def main():
    # pi-subagent propagates this marker to Pi, Claude, and Codex children.
    if os.environ.get("PI_SUBAGENT_DEPTH", "0") != "0":
        return
    try:
        event = json.loads(sys.argv[2]) if len(sys.argv) > 2 else json.load(sys.stdin)
    except (ValueError, OSError):
        return
    if not isinstance(event, dict) or event.get("agent_id"):
        return
    if event.get("hook_event_name") != "Stop":
        return
    cwd = event.get("cwd") or os.getcwd()
    name = {"pi": "pi", "claude": "CC", "codex": "cdx"}[sys.argv[1]]
    label = multiplexer_label()
    title = f"{name}@{short_path(cwd)}" + (f": {label}" if label else "")
    message = event.get("last_assistant_message") or f"작업 완료: {Path(cwd).name}"
    try:
        subprocess.run(
            [str(Path.home() / ".local/bin/notify"), "--id", cwd, title, message[:2000]],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, timeout=8, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        pass  # Notification delivery must not interrupt the agent.


if __name__ == "__main__":
    main()
