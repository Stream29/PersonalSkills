# AGENTS.md

- Load bootstrap skills (agent-preference, better-natural-language-workflow, agent-script, ask-user, kanban-workflow).
- Think through control flow within scope first; batch work into one terminal call instead of fragmenting tool calls.
- Use terminal tools to gather context information within less tool calls.
- Remove temp files/worktrees and release resources to avoid resource leak.
- Never compete for user's compute, windows, or devices; if user takes over a resource, stop affected op without reclaiming.
- Reference files with URI format and line numbers.
