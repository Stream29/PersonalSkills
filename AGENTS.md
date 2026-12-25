# PersonalSkills

- Use `harness/` for agent coordination, task handoffs and shared project context; `skills/` for task-specific capabilities. `skills/devices/` is one private submodule for device guides and elevation.
- Load shared skills by name from `~/.agents/skills/`: `kanban-workflow` for `kanban/`, `checklist-workflow` for `checklist/`, `agent-script` for task scripts, `better-skill-workflow` for authoring/reviewing skills, and `personal-agent-home` for symlink syncing into `~/.agents/`.
- Keep local runtime state (such as SQLite ledgers, cursors, and caches) outside this repository (e.g. under `${XDG_STATE_HOME:-~/.local/state}/`).
- Never record credentials, private session transcripts, raw payloads, or PII in skills, `kanban/`, or `checklist/`. Use sanitized summaries, repo paths, and session/commit IDs only.
- Do not commit, push, sync remote devices, or enable live schedules without explicit user authorization.
