---
name: idea-mcp
description: "Use when working with IntelliJ IDEA via `kodex idea`."
---

# IDEA MCP

Use `kodex idea` CLI instead of MCP tool calls directly.

If it is unavailable, reconnect on your own or ask the user.

Prefer native agent tools for database access, file operations, patches, reads, VCS, and terminal commands. Do not use Database-specific, Patch, Read, Terminal, or VCS tools, or File tools other than `open_file_in_editor`; IDEA terminal execution also has timeout and output constraints.
