# Kanban Pipeline

```kotlin
@file:Import("operations.md")

// For setup only. A known role goes straight to its guide. No extra coordinator.
actual fun selectPipelineEntries(work: Work): List<Pair<Path, String>> {
    val roles = `Match only requested roles to the project's existing owners by board and scope.
        Keep filters, grants, review gates and delivery policies with the project`(work)
    return `Select the guide path and function from operations.md for each assignment, not the next
        phase. Preserve the caller's choice of target. Watching is opt-in; pause beats a wake.
        Planner hands off settled cards; a mandated Worker executes within its delegation`(roles)
}

// A launch, schedule or restart names ~/.agents/skills/kanban-workflow/<file>, function, workspace,
// project policy, grants and recovery pointers. Activation needs explicit permission. Check prior
// receipts first; never repeat an uncertain launch.
```
