---
name: gui-capture
description: Launch games and GUI apps off the live desktop and capture screenshots or animations of them. Use before any automated run that needs rendered frames (gameplay, UI, visual checks, screenshots, recordings) and when showing captures in PRs, reports or replies.
---

# GUI capture

- Run headless (`godot --headless`, or the engine's equivalent) whenever the run needs no rendered frame.
- Never open a window on the live desktop: it takes the user's mouse focus. A repository rule naming `xvfb-run` does
  not override this (with `WAYLAND_DISPLAY` set, the app still opens on the desktop). Prefix every command that can
  start the app, wrappers and test recipes included, with `env -u WAYLAND_DISPLAY -u DISPLAY`.
- Runs that need frames: launch muted in headless gamescope.
  1. Run with `PULSE_SINK=agent_mute`. Create that one shared null sink only when it is missing
     (`pactl list short sinks | rg -q '\sagent_mute\s' || pactl load-module module-null-sink sink_name=agent_mute`)
     and never unload it: a killed run skips its cleanup, so per-run sinks pile up in the desktop's output list
     (hook `null_sink.py`). Sound only when asked. For SDL apps also set `SDL_AUDIODRIVER=dummy`: with only
     `PULSE_SINK`, an SDL game picked PipeWire and played on the speakers.
  2. `gamescope --backend headless -W 1920 -H 1080 -w 1920 -h 1080 -- <cmd>`.
  3. Capture with `GAMESCOPE_WAYLAND_DISPLAY=<socket> gamescopectl screenshot <path>`. Read `<socket>` from the
     run's log (`Running compositor on wayland display '<socket>'`): the user's own game may hold `gamescope-0`
     (hook `private_profile.py`).
  4. Record video from the run's PipeWire node (`stream available on node ID: <n>` in its log):
     `timeout -s INT <s> gst-launch-1.0 -e pipewiresrc path=<n> do-timestamp=true ! videoconvert ! videocrop
     left=<l> right=<r> top=<t> bottom=<b> ! videorate ! video/x-raw,framerate=30/1 ! vp8enc deadline=1 cpu-used=8
     target-bitrate=8000000 ! matroskamux ! filesink location=<out.mkv>`. Crop to the action while recording: the
     default bitrate blurs 1080p tiles, and a slower encoder (`end-usage=cq`, 20 Mb/s) fell behind and cut the
     recording short. Check the duration and a frame contact sheet before encoding.
  Java games ignore HOME: pass `-Duser.home=<profile>` (a ModTheSpire run with only `HOME=` overwrote the user's
  mod list).
  Not Xvfb: its OpenGL is software llvmpipe, gamescope's is hardware.
- A CI capture is the last step: first run its driver locally on a local build until the frames show the scene and
  the expected before/after gap (size the scene from the benchmark times), then push once for the timed recording.
- A perf capture is one animated WebP per benchmarked scene. It shows before and after side by side on the same
  task, with the in-game clock (give the character a watch) and a bar under each side that fills over the wait.
  Never publish a bars-only animation or a `-before`/`-after` file pair. Use the pair only in a before/after table.
  For 2 standalone images, publish one side-by-side WebP. Numbers go in the table. Captions use player words, never
  where it ran (`fork CI`).
- A bug fix capture is two animated WebPs, one before and one after, in a before/after table. Never join them side by
  side.
- Terminal games: record the curses build with `asciinema rec -c 'timeout -k 10s <limit> <cmd>' <file>` (hook
  `capture_timeout.py`). Closing its tmux pane leaves asciinema and the game running and holding VRAM; quit the game
  in-game, and check that its PID is gone before reporting.
- Turn a recording into a PR capture with `scripts/term-capture.py` (`--help` lists the options):
  1. `render <cast> <gif> --start S --end E`: cut launch and menus, keep only the gameplay the PR is about.
  2. Split the capture into one scene per player action. Write `scenes.json` with the first frame of each scene and a
     caption in on-screen words (`enable UPS charging`). Color the result scene `red` for the bug, `green` for the fix.
  3. `encode <gif> <webp> --scenes scenes.json`: lossless WebP with a caption bar. The last frame of each scene stays
     on screen for 2 s, the final frame for 6 s.
  4. View the frame of each result scene before publishing.
  5. `clean <cast> <out.cast> --title T --start S --end E` with the `render` window, then
     `asciinema upload --server-url https://asciinema.org <out.cast> </dev/null`: the raw cast holds the recorded
     command with local paths, and the game can print paths on screen (hook `cast_upload.py`).
  Terminal text is smaller and exact as lossless WebP. Lossy WebP blurs it and is often larger.
- Publish captures on the fork branch `assets/<slug>`. To replace one, push a new file at the same path and keep the
  PR body as is: its URL names the branch. GitHub's image cache can show the old file for a while.
- Re-encode a published WebP only from its source (cast or GIF). Publish the result only if
  `term-capture.py compare <published> <candidate> --source <src>` passes. Without a source, re-encoding a lossy
  file only loses quality.
- Read animation durations with Pillow only after `frame.load()`: `info["duration"]` is 0 before that.
- Give every automated launch a private config and data profile (Cataclysm `--userdir X/ --configdir X/config/`, else
  `XDG_CONFIG_HOME`/`HOME`); a run must never read or rewrite the user's real settings.
- When motion is what changed or what is judged (animation, gameplay, UI transitions), show it as an animation
  (animated WebP) in PRs, reports and replies; stills only for static looks. "Record" means a video recording of the
  run, never a slideshow of screenshots. Static facts (tooltips, card text, tiers) go in separate screenshots, not
  into the animation.
- Capture only verified task windows, never unrelated desktop content. Save screenshots in the repository's
  `.screenshots/` (else the working directory's), in task-specific subfolders, and show relevant ones with paths.
