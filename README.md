# PersonalSkills

My personal skill hub.

## Layout

- `harness/` — How agents coordinate: delegation, user decisions, task handoffs, and shared project context.
- `skills/` — How to perform a specific task, such as writing a document, reviewing code, inspecting workflows, or using a tool.
- `devices/` — Devices as skills, maintained as a Git submodule.

For example, `issue-scan` finds problems and writes cards, so it belongs in `skills/`. The rules for who may advance, approve, and execute those cards belong in `harness/`.

Both directories use `<name>/SKILL.md`. Reference shared skills by name through `~/.agents/skills/`; keep only project-specific skills in the project's `.agents/skills/`. Startup loading is independent of directory placement.
