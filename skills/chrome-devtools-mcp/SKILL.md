---
name: chrome-devtools-mcp
description: "Control or inspect Chrome browser tabs, reuse pages and reconnect via `kodex chrome-devtools`."
---

# Chrome DevTools MCP

Use `kodex chrome-devtools` CLI (or the target host's server, e.g. `kodex chrome-devtools-xiaoxin`) instead of MCP tool calls directly.

The user configures the system/desktop Chrome entry (check `.desktop` `Exec` on Linux) with remote-debugging startup flags so Chrome exposes the endpoint for `--browserUrl` without a manual allow prompt. When starting Chrome, launch that configured entry—calling a raw binary skips those flags and breaks `--browserUrl` (e.g. `HTTP Not Found`).

If unavailable or timed out, reconnect and check the Chrome startup flags and MCP/endpoint state rather than changing the MCP mode; the Chrome DevTools allow prompt only applies to prompt-gated modes (such as `--autoConnect`), not to startup-flag `--browserUrl` connections.

Capabilities: pages & navigation, a11y snapshots & screenshots, input/form interaction, JS/CSS inspection, console/network/logpoints, emulation, Lighthouse, performance traces, heap snapshots, screencasts.

```kotlin
// actual: SKILL.md
expect fun <T> withChromeTab(target: TabTarget, action: (ChromeTab) -> T): T

// Default for all page work. Derive the target from the request. Share one tab across steps.
actual fun <T> withChromeTab(target: TabTarget, action: (ChromeTab) -> T): T {
    val pages = `list_pages on the target browser; remember the original selection`(target)
    // Match the device, origin (including port), account/tenant and resource, not just the title.
    // An isolated task can resume its own isolated page. Never repurpose an unrelated user tab.
    val tab = `Unless explicitly asked for another tab, first revalidate this task's pageId, then try
        existing target pages. Also allow same-origin reads that need no navigation. Check whether the
        whole operation fits without disturbing user state; skip borrowed pages if isolation is necessary`(pages, target)
        ?: `Only if no suitable page remains, new_page once (background=true by default). Record its
            confirmed pageId, not a URL match. On uncertain creation reconcile list_pages and the original
            receipt; stop if unresolved, never blindly reopen or claim an unknown page`(target, pages)
    try {
        `Use pageId directly where supported; otherwise select_page with bringToFront=false as needed.
            Recheck after interruption; stop on takeover or identity drift`(tab)
        return action(tab)
    } finally {
        // isOwnedTemp requires our creation receipt, including on resume. Attempt both cleanup steps
        // independently and report errors without masking the original failure.
        `Only close_page by confirmed ID if still our temporary page. Keep borrowed tabs, handoffs
            and pages still needed for follow-up. On takeover skip both steps even if pageId is unchanged`(tab, target)
        `Restore the prior selection without focus only if still present and our change wasn't superseded`(pages, tab)
    }
}
```
