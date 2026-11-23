---
name: local-environment
description: Local machine, shell, tools, scripts and code style. Use when writing shell commands or scripts, choosing or installing a tool, writing code in a repository without its own style rule, researching an unfamiliar term, or modifying local config, XDG variables, /tmp/pi, downloads, Termux phone files or personal machine paths.
---

# Local Environment

- `/tmp/pi` may be modified.
- Use SI units and RFC 3339 timestamps.
- For XDG environment variables, update `~/.fish/config/conf.d/xdg.fish`.
- `phone` is Termux over Tailscale port `8022`; copy downloads with `scp <file> phone:~/storage/downloads/`.
- `/home/scarf/repo/cata/Cataclysm-BN` is the Cataclysm-BN main worktree; use it for upstream main automation unless the user explicitly requests another clone/worktree.
- `/home/scarf/repo/cata/Cataclysm-DDA` is the local blobless Cataclysm-DDA reference clone; reuse it for DDA code/history research and update it with blobless fetches instead of creating duplicate `/tmp` clones.
- CBN main auto-build config is git-tracked in `/home/scarf/repo/cbn-main-build`; `~/.local/bin/cbn-main-build` and the user systemd units are symlinks into that repo.
- On this KDE Wayland session, `loginctl IdleHint` stays `no` during ordinary idle time; do not use it as the gate for local idle automation. For CBN main auto-builds, block only non-exempt Steam games; do not block Cataclysm-BN, local validation binaries, or GameMode alone. Blue Archive/BA is exempt.

## Shell and tools

- Prefer `xh`, `rg --heading`, `fd`, `fzf`, `gh`, `playwright-cli`; check `/llms.txt` for web research. Check a tool's
  canonical invocation before installing or cloning it. Before sending a shell command, scan it for `grep`.
- Pass data-derived patterns after `-e`/`--` so a leading `-` is not parsed as a flag.
- Commands for the user are fish: no Bash-only syntax (`$'...'`, heredocs); use `--body-file` for multiline GitHub text.
- A command that exits 0 with no output is complete.
- Scripts outside a repository's own tooling use bash, fish, Python or TypeScript, whichever is simplest; a single-file
  Cargo script (`cargo +nightly -Zscript <file>.rs`, edition 2024) only when the task needs Rust. Repository tooling
  keeps the repository's language.
- Unfamiliar name or term: search the exact term, then with the user's context and WebSearch `extended`, and open the
  most authoritative hit; label any guess unverified. Rights or ownership claims: verify current primary sources.

## Code style unless the repository differs

- C++ structs, single-line arrow functions, readable ternaries; YAML inline short maps and lists (`env: { FOO: bar }`);
  no generic state class names shared across components.
- Test doubles of external APIs copy response shapes from a real response or the official schema.
