---
name: github-workflow
description: Git commits, branches, worktrees, pushes, GitHub issues and pull requests, checks, and review follow-up. Use before committing, amending, rebasing, pushing, creating a branch or worktree, or creating or updating an issue or PR.
---

# Git and GitHub workflow

## Commits

- Atomic conventional commits, one concern each (`build` for build systems and dependencies); short specific subject;
  body only for essential rationale as bullets; keep wrapper trailers (`Assisted-by`), add no model attribution.
  Squash your iterations of one concern before publishing; never amend another author's commit (hook `amend_author.py`).
- Existing changes are user-owned. When your commit touches paths with them, commit those first as a checkpoint
  (temporarily revert only your hunks, or stash only your paths), then commit yours. Clean up your own bad edits by
  backing up the files and removing only your hunks.
- Never run `git restore`, `git checkout --` or `git reset --hard` on tracked files the user did not name.
- Before each commit, check `git status --short` and `git diff --cached --name-status`. Stop if files of another person
  are staged.
- Commit and amend by path (`git commit [--amend] -- <paths>`), because the user or an editor can stage files at any
  time. `git add` a new file first, and name both paths of a rename. Git commits the whole working copy of each path,
  so check `git diff HEAD -- <paths>` for edits that are not yours. Amend only a message with
  `git commit --amend --only`. Finish a merge, cherry-pick, or revert without paths.
- Verify `HEAD` before amend. Read `git show --stat HEAD` before claiming a commit or pushing it, and push in a later
  call. Reverts name the commits and the reason.
- Bug fix with a reproducer: see the focused test fail on the unfixed code, then make it pass. Commit the test and
  the fix together. Split them only when really needed.
- Before committing a fix and before accepting one in review, trace every caller of each changed function (for a
  virtual method, the callers of the base method), including cancelled and interrupted paths, and say what each now
  does. For a check over data relations (`cancels`, `prereqs`, flags), search the data for one-way entries and test
  that direction. A test of the reported path alone does not prove the fix (BN hook `caller-audit`).
- Every behavior a commit message claims needs a test in that commit. Pad Markdown table columns so they line up raw
  (`deno fmt --ext md -`).
- Long-lived branch: write a diff budget (added lines, tests and tooling included, sized to the gain or defect) into
  its goal before the first commit, report `git diff --shortstat <base>...` at each milestone, redesign when over.
  Put the budget in every lane brief and send over-budget results back. Keep features the branch does not need on a
  separate branch.

## Branches and pushes

- Branch `{type}/{issue-number}/{slug}` or `{type}/{slug}` from `upstream/main`, else `origin/main`. Create and remove
  worktrees with `git gtr` (`git gtr rm <branch> --delete-branch`); a lane building on local commits starts with
  `git gtr new <branch> --from-current`. Before removing a worktree, recheck its HEAD, index and local changes at that
  moment, compare tracked content and modes against retained Git objects, and preserve unexpected changes outside
  disposable storage. Check ownership by the process cwd and open files of that worktree, never by sweeping all
  process environments.
- Force-push with `--force-with-lease` pinned to the expected remote SHA: always allowed on non-default branches; on a
  default branch only on a remote that `gh api user -q .login` owns, or with
  `git config claude.forcePushDefaultBranch true` (hook `force_push.py`).
- Push to a default branch without asking when its remote belongs to `gh api user -q .login` or the repository sets
  `git config claude.pushDefaultBranch true`; unpushed commits from other sessions in the range do not block it.
- Load `personal-repo` before creating a repository or writing a personal README.

## Issues and PRs

- Use `gh`; never comment unless asked. For reports about a bundled component, decide upstream vs host repo first.
- Judge whether a PR or commit changed a file from its file list and diff.
- One PR per change a reviewer judges on its own; fixes of one defect or changes of one kind share a PR. Before opening
  more than 3 PRs for one goal, show the split with additions per PR (hook `stack_size.py`).
- A stacked PR is a GitHub stack made by `gh stack link|submit`; call PRs a stack only after `gh stack view` lists
  them, and give the `github.com/<repo>/stack/<N>` URL. Before pushing a reordered stack, retarget each open PR's base
  first: a pushed base tip that contains an open PR's head marks it merged for good.
- Read the PR template, title and changelog rules and comparable PRs; load `pr-writing` for titles and bodies. Search
  related issues and PRs and link them, plus known source issues, PRs, branches and commits the search missed. Testing
  sections give concrete steps and expected results. Before editing an issue or PR body, fetch it with `gh` and patch a
  saved copy minimally. Put `close #N` first when the PR resolves an issue and close its open subissues. After
  follow-up changes, replace stale PR bullets. Web UI PRs link `playwright-cli` screenshots uploaded to a gist (raw
  URLs); commit no media unasked.
- When asked to open or update a PR, finish and report the URL or the exact blocking command and output.
- After opening a PR, push follow-ups only when asked. After each push, watch checks with one background
  `gh pr checks <pr> --watch --fail-fast --interval 600`; none after metadata-only edits unless asked. For CI auth
  failures, compare the same step on recent PRs. Rerun timed-out validation with enough timeout.
- Authorized pushes happen before the final response, after the review gate; report the pushed range or the blocker.
- Stacked branches: before pushing, build each branch tip and run its tests; a test can use data that only a later
  commit adds.
- CI, release, platform or build changes: run the real workflow (a fork counts) on the final revision, including
  failure paths, before opening or marking a PR ready.
- On CI failure after an intentional behavior change, check stale expectations first. Isolate Git fixture
  subprocesses from inherited `GIT_*` variables and user config.
- Treat `CHANGES_REQUESTED`, "still broken" and follow-up screenshots as a new bug report: reproduce the exact symptom.

## Stacked PRs

- Confirm splits above three PRs. Use `gh stack link|submit`. Check `gh api repos/<owner>/<repo> --jq .permissions`
  and push with `--remote upstream` when permitted. Create PRs with validated bodies before linking. Never use
  `gh stack link --open` on branches without PRs. For drafts, edit the body before marking ready.
- For Cataclysm-BN commits that must remain separate on main, include `please rebase merge.` in the PR body.
- Bound polling loops and use `gh run watch <id> --exit-status`.
