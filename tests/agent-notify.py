import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("agent_notify", ROOT / "bin/agent-notify.py")
notify = importlib.util.module_from_spec(spec)
spec.loader.exec_module(notify)


class NotifyTests(unittest.TestCase):
    def invoke(self, event, provider="claude", depth=None, argv_payload=False):
        args = ["agent-notify.py", provider]
        if argv_payload:
            args.append(json.dumps(event))
        env = {} if depth is None else {"PI_SUBAGENT_DEPTH": depth}
        with patch.dict(os.environ, env, clear=True), patch.object(sys, "argv", args), \
                patch.object(sys, "stdin", io.StringIO(json.dumps(event))), \
                patch.object(notify.subprocess, "run") as run:
            notify.main()
        return run

    def test_root_stop_all_providers(self):
        for provider in ("pi", "claude", "codex"):
            with self.subTest(provider=provider):
                run = self.invoke({"hook_event_name": "Stop", "cwd": "/tmp/a b",
                                   "last_assistant_message": "검증 완료: $(never-run)"},
                                  provider, argv_payload=provider == "pi")
                self.assertEqual(run.call_count, 1)
                args = run.call_args.args[0]
                self.assertEqual(args[1:3], ["--id", "/tmp/a b"])
                titles = {"pi": "pi@/t/a b", "claude": "CC@/t/a b", "codex": "cdx@/t/a b"}
                self.assertEqual(args[-2], titles[provider])
                self.assertEqual(args[-1], "검증 완료: $(never-run)")

    def test_all_notifications_include_working_directory(self):
        for provider in ("pi", "claude", "codex"):
            for cwd in (None, "/tmp/a b", "/"):
                with self.subTest(provider=provider, cwd=cwd):
                    run = self.invoke({"hook_event_name": "Stop", "cwd": cwd}, provider,
                                      argv_payload=provider == "pi")
                    self.assertIn(f"@{notify.short_path(cwd or os.getcwd())}", run.call_args.args[0][-2])

    def test_shows_multiplexer_session_and_tab_in_title(self):
        for provider, title in (("pi", "pi@/t/a b: bn:sort"), ("claude", "CC@/t/a b: bn:sort"),
                                ("codex", "cdx@/t/a b: bn:sort")):
            with self.subTest(provider=provider), \
                    patch.object(notify, "multiplexer_label", return_value="bn:sort"):
                run = self.invoke({"hook_event_name": "Stop", "cwd": "/tmp/a b"}, provider)
                self.assertEqual(run.call_args.args[0][-2], title)

    def label(self, env, stdout="", error=None):
        result = notify.subprocess.CompletedProcess([], 0, stdout=stdout)
        with patch.dict(os.environ, env, clear=True), \
                patch.object(notify.subprocess, "run", return_value=result, side_effect=error) as run:
            return notify.multiplexer_label(), run

    def test_reads_zellij_tab_of_own_pane_not_focused_tab(self):
        panes = [{"id": 3, "is_plugin": True, "tab_name": "plugin"},
                 {"id": 3, "is_plugin": False, "tab_name": "sort", "title": "Sort pull requests"},
                 {"id": 4, "is_plugin": False, "tab_name": "focused"}]
        label, run = self.label({"ZELLIJ_SESSION_NAME": "bn", "ZELLIJ_PANE_ID": "3",
                                 "TMUX_PANE": "%1"}, json.dumps(panes))
        self.assertEqual(label, "bn:sort")
        self.assertEqual(run.call_args.args[0], ("zellij", "action", "list-panes", "--tab", "--json"))

    def test_reads_zellij_pane_title_when_tab_has_default_name(self):
        # Zellij gives an unnamed tab the name "Tab #18". The user knows the tab by its pane title.
        for tab_name, expected in (("Tab #18", "bn:sort"), ("Tab #18 old", "bn:Tab #18 old")):
            with self.subTest(tab_name=tab_name):
                panes = [{"id": 27, "is_plugin": False, "tab_name": tab_name, "title": "sort"}]
                label, _ = self.label({"ZELLIJ_SESSION_NAME": "bn", "ZELLIJ_PANE_ID": "27"},
                                      json.dumps(panes))
                self.assertEqual(label, expected)

    def test_reads_tmux_session_and_window_of_own_pane(self):
        label, run = self.label({"TMUX_PANE": "%7"}, "bn:sort\n")
        self.assertEqual(label, "bn:sort")
        self.assertEqual(run.call_args.args[0], ("tmux", "display-message", "-p", "-t", "%7", "#S:#W"))

    def test_omits_label_outside_multiplexers_or_when_query_fails(self):
        for env, stdout, error in (
            ({}, "", None),
            ({"ZELLIJ_SESSION_NAME": "bn", "ZELLIJ_PANE_ID": "9"}, "[]", None),
            ({"ZELLIJ_SESSION_NAME": "bn", "ZELLIJ_PANE_ID": "9"}, "not json", None),
            ({"ZELLIJ_SESSION_NAME": "bn", "ZELLIJ_PANE_ID": "9"}, "", OSError),
            ({"TMUX_PANE": "%7"}, "", notify.subprocess.TimeoutExpired("tmux", 2)),
        ):
            with self.subTest(env=env, stdout=stdout, error=error):
                label, run = self.label(env, stdout, error)
                self.assertEqual(label, "")
                self.assertEqual(run.call_count, 0 if not env else 1)

    def test_short_path_matches_fish_prompt_pwd(self):
        home = str(Path.home())
        for path, expected in (
            (home, "~"), (f"{home}/repo/Cataclysm-BN", "~/r/Cataclysm-BN"),
            (f"{home}/.config/pi/bin", "~/.c/p/bin"), ("/usr/local/bin", "/u/l/bin"),
            ("/", "/"), ("/tmp", "/tmp"),
        ):
            with self.subTest(path=path):
                self.assertEqual(notify.short_path(path), expected)

    def test_subagents_and_unrelated_events_never_notify(self):
        for event, depth in (
            ({"hook_event_name": "Stop"}, "1"),
            ({"hook_event_name": "Stop"}, "2"),
            ({"hook_event_name": "Stop"}, "invalid"),
            ({"hook_event_name": "Stop", "agent_id": "child"}, None),
            ({"hook_event_name": "Notification", "agent_id": "child"}, None),
            ({"hook_event_name": "Notification", "notification_type": "agent_completed"}, None),
            ({"hook_event_name": "SubagentStop"}, None),
            ([], None),
        ):
            with self.subTest(event=event, depth=depth):
                self.assertEqual(self.invoke(event, depth=depth).call_count, 0)

    def test_notifications_never_deliver(self):
        for provider in ("pi", "claude", "codex"):
            for reason in (None, "idle_prompt", "permission_prompt", "agent_completed"):
                for message in (None, "Input needed", "x" * 3000):
                    with self.subTest(provider=provider, reason=reason, message_length=len(message or "")):
                        run = self.invoke({"hook_event_name": "Notification", "cwd": "/tmp/a b",
                                           "agent_type": "reviewer", "notification_type": reason,
                                           "message": message}, provider, depth="0",
                                          argv_payload=provider == "pi")
                        self.assertEqual(run.call_count, 0)

    def test_missing_message_and_bounded_message(self):
        for provider in ("pi", "claude", "codex"):
            with self.subTest(provider=provider):
                run = self.invoke({"hook_event_name": "Stop", "cwd": "/tmp/project"}, provider)
                self.assertEqual(run.call_args.args[0][-1], "작업 완료: project")
                run = self.invoke({"hook_event_name": "Stop", "last_assistant_message": "x" * 3000},
                                  provider)
                self.assertEqual(len(run.call_args.args[0][-1]), 2000)

    def test_delivery_failure_is_nonblocking(self):
        with patch.object(notify.subprocess, "run", side_effect=OSError):
            with patch.object(sys, "argv", ["agent-notify.py", "pi", '{"hook_event_name":"Stop"}']):
                notify.main()


if __name__ == "__main__":
    unittest.main()
