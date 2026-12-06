import { homedir } from "node:os";
import { join } from "node:path";
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";

/// After a bash call that runs `gh pr ...` or `git push`, set rebase auto-merge on the user's open BN PRs whose body
/// asks for a rebase merge. Shares `auto_merge.py --sweep` with Claude Code and agy: #11179 asked for a rebase
/// merge, had no auto-merge, and a maintainer squash-merged it.
const TRIGGER = /\bgh\b[^\n]*\bpr\b|\bgit\b[^\n]*\bpush\b/;
const SWEEP = join(homedir(), ".config/claude/hooks/auto_merge.py");

export default function (pi: ExtensionAPI) {
  pi.on("tool_result", async (event, ctx) => {
    if (event.toolName !== "bash" || event.isError) return;
    const command = String((event.input as { command?: unknown } | undefined)?.command ?? "");
    if (!TRIGGER.test(command)) return;
    const run = await pi.exec("python3", [SWEEP, "--sweep"], { signal: ctx.signal, timeout: 60000 });
    if (run.code === 0) return;
    const text = `auto-merge check failed (exit ${run.code}): ${run.stderr.trim()}\n`
      + `Fix the cause, then run: python3 ${SWEEP} --sweep`;
    return { content: [...event.content, { type: "text", text }] };
  });
}
