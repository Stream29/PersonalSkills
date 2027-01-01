# PersonalSkills

My personal skill hub.

## Layout

- `harness/` — How agents coordinate: delegation, user decisions, task handoffs, and shared project context.
- `skills/` — How to perform a specific task, such as writing a document, reviewing code, inspecting workflows, or using a tool.
- `skills/devices/` — One private submodule for device access and local or remote elevation. Initialize it with `git submodule update --init -- skills/devices` before linking skills. When an authorized workspace needs the pinned management materials, run `git -C skills/devices submodule update --init -- DeviceManagement` from the `PersonalSkills` root without recursing; it does not replace the standalone management repository. Load only the target's guide and, for `sudo` or `run0`, `sudo-permission.md`.

Shared skills use `<name>/SKILL.md` for discovery. A shared entry can select several guides without loading the entire directory. When the caller already knows the operation, reference the guide directly, e.g. `~/.agents/skills/development-tools/gradle.md` or `~/.agents/skills/development-conventions/better-mermaid-workflow.md`.

Every public top-level Skill function has one [AgentScript](harness/agent-script/SKILL.md#skill-exports) `expect` signature and one `actual` implementation. Keep defaults on the declaration. The implementation may be in the same file or in a named guide, as in [Apps and Services](skills/apps-and-services/SKILL.md) for Feishu/Lark, Google Flow, Telegram Web and 纯K casting.

Keep only project-specific skills in the project's `.agents/skills/`. Startup loading is independent of directory placement.

[Better Skill Workflow](skills/better-skill-workflow/SKILL.md) separates [authoring and review](skills/better-skill-workflow/author-and-review.md) from [Kodex session scans](skills/better-skill-workflow/skill-scan.md). Scheduled scans (`inspectDaily`) and their reserved reviews (`reviewCandidate`) use `~/.agents/skills/better-skill-workflow/skill-scan.md` directly.

## Kanban

The single [kanban-workflow](harness/kanban-workflow/SKILL.md) entry defines `Phase` and `Task`. Its [operation index](harness/kanban-workflow/operations.md) maps public signatures to their guides. Use [cards](harness/kanban-workflow/cards.md) for Draft, [planAndEnqueue](harness/kanban-workflow/planner.md) for single-card Planning, [execution](harness/kanban-workflow/execution.md) for claiming and running a card, and [delivery](harness/kanban-workflow/delivery.md) for board and Git handoffs.

For a [pipeline](harness/kanban-workflow/pipeline.md), select only the requested roles:

- [Producer](harness/kanban-workflow/producer.md) tracks plan changes and deliveries. [Issue Scan](harness/kanban-workflow/issue-scan.md) reviews a specified target or selects one behavior when explicitly asked.
- [Planner](harness/kanban-workflow/planner.md) plans and enqueues with authority; [Review](harness/kanban-workflow/review.md) runs the bound decision dialogue.
- [Worker](harness/kanban-workflow/worker.md) needs separate execution authority.
- [Supervisor](harness/kanban-workflow/supervisor.md) checks progress independently, without operating the queue.

For scheduled or resumed work, name the role file and function directly, e.g. `~/.agents/skills/kanban-workflow/planner.md` → `advanceDiscussions(board, watch = true)`. Keep filters, grants, review gates, delivery policies and schedules in the project.
