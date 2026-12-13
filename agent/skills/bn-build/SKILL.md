---
name: bn-build
description: Configure, build, test or benchmark Cataclysm-BN on this machine.
---

# Cataclysm-BN

- Prefer the repo justfile. For a manual tiles configure use absolute compiler paths and clear the stale runtime
  override with `PATH=/usr/bin:$PATH cmake --preset <preset> -DCMAKE_C_COMPILER=/usr/bin/clang
  -DCMAKE_CXX_COMPILER=/usr/bin/clang++ -U CMAKE_RUNTIME_OUTPUT_DIRECTORY -DTILES=ON -DCURSES=OFF`.
- Serialize builds with `flock $XDG_RUNTIME_DIR/bn-build.lock systemd-run --user --wait --collect
  --slice=bnwork-build.slice`. Wait for tests using the same build tree before rebuilding. Prefer CI when the
  build queue exceeds 600 s unless local evidence is needed.
- Release the build lock before the full suite. Use `flock $XDG_RUNTIME_DIR/bn-suite.lock systemd-run --user
  --wait --collect --slice=bnwork.slice` for the suite. Focused tests need no suite lock. Set a unit time and
  memory limit. Pass `-w NoTests` to cata_test and check the selected count.
- Run CPU benchmarks on CI. For local GPU measurements set `CATA_TEST_COMPUTE_ACCELERATION=gpu`.
