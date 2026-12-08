import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";

// Zellij records only pi's argv, so a pane started with a bare `pi` comes back empty.
// Set the pane's resurrect command to open the current session on every session start.
export default function (pi: ExtensionAPI) {
  if (!process.env.ZELLIJ_PANE_ID) return;
  if ((process.env.PI_SUBAGENT_DEPTH ?? "0") !== "0") return;

  pi.on("session_start", async (_event, ctx) => {
    if (!ctx.hasUI || !ctx.sessionManager.getSessionFile()) return;
    await pi.exec("zellij", [
      "action",
      "set-resurrect-command",
      "--cwd",
      ctx.cwd,
      "--",
      "pi",
      "--session-id",
      ctx.sessionManager.getSessionId(),
    ], { timeout: 5000 });
  });
}
