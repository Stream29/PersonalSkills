---
name: chrome-devtools-mcp
description: "Use when controlling or inspecting Chrome via `kodex chrome-devtools`."
---

# Chrome DevTools MCP

Use `kodex chrome-devtools` CLI (or the target host's server, e.g. `kodex chrome-devtools-xiaoxin`) instead of MCP tool calls directly.

The user configures the system/desktop Chrome entry (check `.desktop` `Exec` on Linux) with remote-debugging startup flags so Chrome exposes the endpoint for `--browserUrl` without a manual allow prompt. When starting Chrome, launch that configured entry—calling a raw binary skips those flags and breaks `--browserUrl` (e.g. `HTTP Not Found`).

If unavailable or timed out, reconnect and check the Chrome startup flags and MCP/endpoint state rather than changing the MCP mode; the Chrome DevTools allow prompt only applies to prompt-gated modes (such as `--autoConnect`), not to startup-flag `--browserUrl` connections.

Capabilities: pages & navigation, a11y snapshots & screenshots, input/form interaction, JS/CSS inspection, console/network/logpoints, emulation, Lighthouse, performance traces, heap snapshots, screencasts.
