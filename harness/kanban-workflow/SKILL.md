---
name: kanban-workflow
description: Use for multi-step work, kanban task tracking, phase transitions and single-card execution.
---

# Kanban Workflow

Reuse existing project task locations, or create `/tmp/kanban-<topic>` when absent.

```kotlin
@file:Import("../agent-script/SKILL.md")

// Load only the assigned role (resolve beside this skill or under ~/.agents/skills/):
// - kanban-planner/SKILL.md: solve(issue) designs a solution; advanceDiscussions(board) delegates per card; reviewIssue(issue) stops at enqueue.
// - kanban-worker/SKILL.md: consumeExecutableQueue(board, watch) only on explicit queue assignment.
// Ordinary single-card work needs neither role.

enum class Phase(val dir: String) {
    Discussion("kanban/discussion/"),
    Planning("kanban/planning/"),
    Executable("kanban/executable/"),
    Active("kanban/active/"),
    Done("kanban/done/"),
}

/**
 * Markdown document named `YYYY-MM-DD-title.md` (stable unique filename across phases).
 * Tasks form a tree via [parent] and [subtasks]: decomposed work, subagent delegations,
 * and shared resource locks are standalone child [Task] documents imported by [script].
 */
data class Task(
    val fileName: String, // YYYY-MM-DD-title.md
    var phase: Phase,
    val script: TaskScript, // # Task Script (fenced kotlin block written in AgentScript)
    val state: TaskState,   // # Task State (context, resume state, collaboration docs, memory)
    val parent: Task? = null,
    val subtasks: List<Task> = emptyList(),
    val dependencies: List<Task> = emptyList(),
)

/** Edit kanban/Draft.md (standalone `---` marks a prompt boundary) only when explicitly asked. */
fun promoteDraftItem(draftFile: Path = Path("kanban/Draft.md"), item: DraftItem): Task {
    val task = `Create Task document in`(Phase.Discussion, item.initialIntent)
    `Remove only promoted item from`(draftFile, item)
    return task
}

/** Single card: only follow with runExecutableTask(task) if explicitly asked to implement this card. */
suspend fun planAndEnqueue(task: Task) {
    if (task.phase == Phase.Discussion) {
        `Wait for user to confirm the route`(task)
        task.moveTo(Phase.Planning)
    }
    if (task.phase != Phase.Planning) return
    while (!task.isFullyPlanned || task.hasBlockers) {
        `Fill details, update script/subtasks with user intent, and record decisions`(task)
    }

    // Unfinished execution dependencies gate Active, not admission to Executable.
    if (`User authorized enqueueing this plan`(task)) task.moveTo(Phase.Executable)
}

fun runExecutableTask(task: Task) {
    `Wait until all`(task.dependencies).`reach`(Phase.Done)
    task.withFlock {
        if (claimExecutableTask(task)) runActiveTask(task)
    }
}

fun Task.isReady() = phase == Phase.Executable && dependencies.all { it.phase == Phase.Done }

/** Hold one stable per-card flock, independent of phase path, from claim through execution. */
fun claimExecutableTask(task: Task): Boolean {
    if (!`Reload card and dependencies; verify uniqueness and authorization`(task) || !task.isReady()) return false
    task.moveTo(Phase.Active)
    `Record owner`(task)
    return true
}

/** Resume Active only under the same lock, by its owner or after explicit handoff. */
fun runActiveTask(task: Task) {
    // Advance /*PC*/; on block or interruption keep Active and release resources. Children hold their own flocks.
    `Execute task.script and wait for child task.subtasks unless asked not to`(task)
    `Verify deliverables and required acceptance`(task)
    // When commits are authorized, commit completed work incrementally per task/milestone instead of piling up dirty diffs.
    task.moveTo(Phase.Done)
}
```
