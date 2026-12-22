---
name: gemini-web-acp
description: Use when dispatching work to, operating, or troubleshooting the Gemini Web Task ACP bridge (`xiaoxin` Chrome CDP + `gcp-e2-micro` Kodex Multi-Device MCP Gateway).
---

# Gemini Web ACP

```kotlin
// Source & deploy SOP live in ~/ACodeSpace/push/DeviceManagement:
// - services/kodex-mcp-gateway/  (gcp-e2-micro systemd + Caddy HTTPS Streamable HTTP + OAuth 2.1)
// - services/gemini-web-acp/     (xiaoxin stdio ACP v1 adapter over 127.0.0.1:9222 CDP)
// - checklist/gemini-web-acp.md  (upgrade, DNS cutover, rollback SOP)

fun dispatchToGeminiWeb(task: String, targetEnv: String = "xiaoxin", cwd: String) {
    // Resolve profile ID lazily; never hardcode UUIDs.
    val profile = `Find online profile matching "Gemini Web Task" in`(sh("kodex acp client list"))
        ?: return `Fall back to native agy profile`()
    // Default options: model=neon (or carbon/helium), mode=task, thought_level=high.
    // Task mode avoids Chat mode's repeated permission prompts and hangs, but hides the UI Thinking level toggle
    // (thought_level is pre-applied before switching to Task and directly active only in mode=chat).
    // Cross-env tasks still run the ACP process on xiaoxin (`--cwd xiaoxin:<path>`); the agent reaches other
    // devices (e.g. macbook) through Kodex Multi Device Gateway `spawn_terminal(env=..., ctx=...)`.
    sh("kodex agent spawn --name <name> --cwd xiaoxin:$cwd --acp-client ${profile.id} --acp-config model=neon --acp-config mode=task --message ...")
}

fun runtimeContracts() {
    // 1. Env propagation: adapter registers bridge KODEX_* env vars in gateway memory (/internal/contexts)
    //    and gives the model an opaque `ctx` handle; never put tokens in prompts or shell args.
    //    Passing `ctx` to `spawn_terminal` makes Kodex Backend natively inject KODEX_AGENT_ID /
    //    KODEX_INVOCATION_ID / KODEX_BACKEND_TOKEN into spawned terminals (`kodex agent commit`, `agent spawn`, `ask`).
    // 2. Context prefix: Kodex omits workspace docs for ACP (`includeWorkspaceDocs = false`); adapter scans
    //    local ~/.agents + project AGENTS.md & SKILL.md frontmatter via context_prefix.py.
    // 3. Composer limit (~9.7k chars): prompts > 8.2k chars automatically spill to
    //    xiaoxin:~/.config/gemini-web-acp/prompts/ for the model to read via `spawn_terminal`.
    // 4. Concurrency & safety (enforced in the ACP adapter layer, cross-process via fcntl.flock):
    //    - `max_concurrent = 4` hard cap (`--max-concurrent` / `GEMINI_WEB_MAX_CONCURRENT`); 5th+ concurrent
    //      `session/prompt` fails fast with `GeminiWebError` (0 Chrome RAM / 0 Google requests; caller falls back).
    //    - `min_open_interval = 3.0s` between `gemini.google.com` page opens (`--min-open-interval`) to avoid
    //      simultaneous burst navigations (benchmarked: N=4 & N=6 passed 100%, N=8 rapid burst hit `/sorry/`).
    //    - Idle tabs auto-close after 120s between turns (`--idle-tab-close-sec`) and re-open lazily on resume.
    //    - Shared 180s fail-fast cooldown (`backoff.json`) on `/sorry/` or login redirect—never attempt anti-bot
    //      bypass; fall back to native `agy` and let the user clear verification if needed.
}

fun troubleshoot() {
    // Gateway health & logs (never print secret.json / gateway.json values):
    //   gcp-e2-micro: `systemctl status kodex-mcp-gateway caddy`, `journalctl -u kodex-mcp-gateway -n 80`
    // ACP probe & browser CDP on xiaoxin:
    //   `kodex acp client probe --id <profile-id>`
    //   xiaoxin: `curl -fsS http://127.0.0.1:9222/json/version`
    // Known web DOM pitfalls handled in gemini_driver.py:
    // - Hidden mat-progress-spinner: check offsetParent != null and non-zero bounding rect.
    // - Background tab Quill submit & shared draft: serialize ~1.5s `Target.activateTarget -> Ctrl+A/BS ->
    //   insertText -> Send` under `submit.lock` and scrub `localStorage['gemini_chat_drafts_*']['__new_chat__']`.
    // - TrustedHTML CSP: use replaceChildren() / CDP Input, never innerHTML.
    // - Tool schema updates: adapter auto-clicks `Always allow` inside model-response and advances baseline.
}
```
