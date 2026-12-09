---
name: long-runs
description: Run and wait on long jobs (test suites, builds, captures, workers, benchmarks) and stop them. Use before launching any job that may run longer than a minute, before waiting on a background job, and before killing a process.
---

# Long runs

- Run each job as a transient unit, as a tracked background task:
  `flock $XDG_RUNTIME_DIR/<group>.lock systemd-run --user --quiet --wait --collect --slice=bnwork.slice
  --unit=<label> -p RuntimeMaxSec=<limit> -p MemoryMax=<limit> -p MemorySwapMax=0
  -p StandardOutput=append:<log> -p StandardError=append:<log> <script>`
- One lock file per shared resource serializes the group; the time limit excludes lock wait; the exit code is the
  job's, 1 on timeout. The memory limit is a measured or generous bound well under the machine's RAM, so a runaway
  job dies alone. Test data uses the smallest size that shows a missing bound, never huge sizes.
- Start a unit that compiles with `--slice=bnwork-build.slice`. Units in that slice get CPU before other work. Run a
  full test suite as its own unit in `bnwork.slice` under `<project>-suite.lock`, and do not hold the build lock for
  it. Builds then do not wait behind the suite, and only one suite runs at a time.
- Use a fresh log name per run. Watch with `systemctl --user list-units '<prefix>*'` and the log; do independent work
  meanwhile. While a repro, bisect, or red-green unit is still queued or running, do not report a confirmed root cause
  or fix: report only unit status, label any unrun hypothesis `unverified`, and never kill a running bisect unit to
  rush a PR before the suspect commit is verified.
- Never wait with `sleep` chains, timeout-capped polls, or name/pattern checks (`pgrep -f` matches its own shell;
  `pgrep -x` sees other worktrees). Wait on an exact PID (`waitpid <pid>`) or output file (`inotifywait`); a waiter
  also ends when its job exits or fails, never only on an expected output string.
- Before fanning out a new command shape, run one minimal instance and confirm its expected output.
- Before launching a job (local or CI) that may run over 10 minutes, list its steps with expected times. Run
  independent steps at the same time (CI: one job per step, e.g. one build job per revision); keep on one machine
  only steps whose results must share it, such as before/after timings.
- "Running" is not progress: past the expected duration, check output growth, CPU time and log lines; kill, fix and
  requeue a stalled job at once. Write down the expected end time of every wait and check the job yourself when it
  passes: a waiter that hangs sends no notification.
- A waiter script exits non-zero on any command error, and every retry loop has an attempt or time limit (hook
  `poll_bound.py`). Wait on a CI run with one `gh run watch <id> --exit-status`; check that `gh workflow run`
  succeeded before looking up its run. API rate-limit errors are shared across sessions and must end the script.
- Change how jobs run (batching, serializing) only for a verified cause. For an unexplained infrastructure failure,
  rerun only the failed job.
- Stop only processes you started, by the PID or unit recorded at launch; never kill by name, pattern or binary path.
  Before reporting or accepting delegated work, stop its leftover background shells and processes.
- Claude Code: `systemd-run`, `flock`, `systemctl`, `gio` and `gh` leave the sandbox only when the Bash call is that
  command alone with absolute paths (no `cd`, `;`, `&&` or pipe).
- Filter long logs to failures and the summary line before reading them.
- Stop desktop automation on compositor timeouts or capture permission errors; investigate read-only instead of
  retrying another backend.
