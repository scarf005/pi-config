---
name: pr-writing
description: Write or edit pull request templates, titles, and bodies, and existing PR or issue bodies, in plain, concise prose. Use when opening or updating a PR, editing a PR or issue body, or changing a repository PR template; remove AI filler without losing reviewer-relevant facts.
---

# PR writing

Read `references/samples.md` first. They are the user's own PR bodies. Write the new body as the user would write
one more of them: same length, same lowercase short lines, numbered lists instead of paragraphs. The hook
`pr_writing.py` denies a body with more than 120 words of prose.

- Read the repository template, the diff and the validation results. Search related issues and PRs with `gh search`
  and link them; `close #N` goes first.
- When the brief quotes the user's words, put them in the body as they are. Do not recast a goal as a problem.
- Title: what the player or user gets, in their words, never the code mechanism; perf titles add the measured
  speedup (`perf: make waiting faster with fire nearby (up to 10x faster)`, hook `pr_writing.py`). Use `ci:` or
  `build:` for CI or build speedups (`ci: speed up macOS PR builds (up to 82x faster)`).
- Why: the goal or the symptom, plus the link where it was found. `fixes #N` alone when the issue states the symptom.
- How: the mechanism of the fix (which check, value or step the code or data now does differently), as short
  imperatives. Never restate the title or the player-visible result there (`let flying vehicles autodrive again` is
  the title, `check visible traps after the open air check` is How). Link one example instead of explaining how
  something works.
- Testing: one CI run link, `local tests pass`, a capture with a few words naming what it shows, or numbered steps a
  player can repeat. `wip` when manual testing is pending. Only checks that ran.
- PRs that change gameplay, UI or game data show the behavior in Testing as an image (animated WebP for a sequence),
  hosted as a GitHub attachment or on a fork branch `assets/<slug>`.
- Performance PRs, merged or not, show the speedup in Testing as animated WebP: a before/after game screen recording
  for gains a player sees in game (`gui-capture`), one per benchmarked scene with a bar under each side, never a
  bars-only animation. The before/after table gives the median of 5 rounds (hook `pr_writing.py`).
- Remove empty optional sections and `N/A`. Keep required checklists and disclosure footers once.
- Editing an existing body: save it first, patch only what the brief asks, keep human prose, checklist state, media
  and generated blocks.
- A new template asks only for what reviewers use, with prompts in HTML comments.
