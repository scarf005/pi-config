import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("term-capture.py")


class CleanTest(unittest.TestCase):
    def test_clean_drops_command_and_keeps_only_the_window(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, out = Path(tmp, "in.cast"), Path(tmp, "out.cast")
            header = {"version": 3, "term": {"cols": 80, "rows": 24}, "timestamp": 1,
                      "command": "/home/someone/game --userdir /tmp/x/", "env": {"SHELL": "/bin/bash"}}
            # v3 times are intervals: events at t=1, 3, 6, 10
            events = [[1, "o", "menu"], [2, "o", "start"], [3, "o", "middle"], [4, "o", "end"]]
            src.write_text("\n".join(json.dumps(x) for x in [header, *events]) + "\n")
            subprocess.run([sys.executable, str(SCRIPT), "clean", str(src), str(out),
                            "--title", "fix: anthill ramp", "--start", "3", "--end", "6"], check=True)
            head, *rest = [json.loads(line) for line in out.read_text().splitlines()]
            self.assertNotIn("command", head)
            self.assertEqual(head["title"], "fix: anthill ramp")
            self.assertNotIn("/home/", out.read_text())
            self.assertEqual([[e[0], e[2]] for e in rest], [[0, "menu"], [0, "start"], [3, "middle"]])


if __name__ == "__main__":
    unittest.main()
