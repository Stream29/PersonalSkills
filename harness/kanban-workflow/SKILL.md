---
name: kanban-workflow
description: Use for multi-step work, kanban task tracking, phase transitions, single-card execution and keeping board changes with Git deliveries.
---

# Kanban Workflow

```kotlin
@file:Import("../agent-script/SKILL.md")

// Reuse project task locations, or create /tmp/kanban-<topic> if absent.
// Seed Discussion cards with known scope. Refine it as planning progresses.
// Single card: approval to enqueue is not permission to execute.
suspend fun planAndEnqueue(task: Task) {
    if (task.phase == Phase.Discussion) {
        syncBoardChanges(task)
        `Wait for user to confirm the route`(task)
        task.moveTo(Phase.Planning)
    }
    if (task.phase != Phase.Planning) return
    while (!task.isFullyPlanned || task.hasBlockers) {
        `Refine scope, script and subtasks with user intent; record decisions in Task State`(task)
    }

    // Unfinished execution dependencies gate Active, not admission to Executable.
    if (`User authorized enqueueing this plan`(task)) task.moveTo(Phase.Executable)
    syncBoardChanges(task)
}

/** Only when explicitly assigned to implement this card. */
fun runExecutableTask(task: Task) {
    `Wait until all`(task.dependencies).`reach`(Phase.Done)
    var claimed = false
    try {
        task.withFlock {
            claimed = claimExecutableTask(task)
            if (claimed) runActiveTask(task)
        }
    } finally {
        if (claimed) syncBoardChanges(task) // Include Done or the last recoverable Active state.
    }
}

// For a queue, load only the assigned role beside this skill or under ~/.agents/skills/:
// - kanban-planner: advanceDiscussions(board, watch) finishes design and any required review before dialogue.
//   The authorized Planner moves unbound cards; only a missing user decision transfers control to a dialogue root.
//   Both stop at enqueue. Only the bound dialogue archives itself.
// - kanban-worker: consumeExecutableQueue(board, watch) executes only authorized work.
// Both default to watch = false. Watching for arrivals does not widen the assignment.

/** Edit kanban/Draft.md (standalone `---` marks a prompt boundary) only when explicitly asked. */
fun promoteDraftItem(draftFile: Path = Path("kanban/Draft.md"), item: DraftItem): Task {
    val task = `Create Task document with the known scope in`(Phase.Discussion, item.initialIntent)
    `Remove only promoted item from`(draftFile, item)
    syncBoardChanges(task) // Include only this item's removal from Draft.
    return task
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
    // Advance /*PC*/ and save results before each code milestone. On interruption keep Active with the next step.
    // Children hold their own flocks and hand their board changes to the delivery owner.
    `Execute task.script and wait for child task.subtasks unless asked not to`(task)
    `Verify deliverables and required acceptance`(task)
    task.moveTo(Phase.Done)
}

// All writers, including direct edits: save state and repair links before a code commit, handoff,
// extended wait, blocked exit or closure. Batch related cards; never commit per /*PC*/ edit or watcher tick.
// Children hand off saved revisions. One delivery owner serializes Git per checkout outside short write locks.
fun syncBoardChanges(vararg cards: Task) {
    if (cards.isEmpty()) return
    // Code commit authorization includes the corresponding board changes, even in the parent repo.
    // No second prompt. Explicit limits win. Board-only work needs its own grant; enqueue is not a Git grant.
    val work = `Match these cards and child handoffs by board, stable filename and saved revision, including interrupted deliveries`(cards)
    if (`No Git-backed board for this delivery`(work)) return
    `Reconcile prior receipts with Git history, index and worktree. Include new cards, both paths of moves and required link edits`(work)
    if (`Authorized edits remain`(work)) {
        // Isolate owned hunks and preserve unrelated staged and unstaged work. Stop on drift or mixed ownership.
        // The board grant does not cover submodule pointers, checklists or other cards.
        if (`Preparing the matching code commit in this checkout`(work)) {
            `Commit the authorized code and saved board changes together once`(work)
        } else {
            // Separate board repo, already committed code, later phase move or explicitly authorized board-only work.
            if (`A required code commit is missing or uncertain`(work))
                return `Keep the dependent board edits local and hand off the missing receipt and paths`(work)
            `Commit only the board delta in its own checkout; cite confirmed code SHAs when applicable`(work)
        }
        `Verify the committed diff includes the saved phase and no unrelated changes`(work)
    }
    // Check even on a clean tree for a later push request. Commit permission never grants push.
    if (`Push authorized for this delivery and target`(work)) {
        `Check each target ref and outgoing range. Stop on unrelated commits or divergence; never force.
            Push only missing authorized commits. Verify code on its remote before pushing the dependent board,
            then verify the board commit on its target branch`(work)
    }
    // On failure or an unknown receipt, reconcile before resuming only the missing step. Never replay the task.
    `Use the existing handoff for changed status only: card revision, pending paths, commit SHA and verified remote per repo`(work)
}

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
    val scope: TaskScope,   // # Task Scope (see agent-script)
    val script: TaskScript, // # Task Script (fenced kotlin block written in AgentScript)
    val state: TaskState,   // # Task State (decisions, grants, evidence and resume state)
    val parent: Task? = null,
    val subtasks: List<Task> = emptyList(),
    val dependencies: List<Task> = emptyList(),
)
```
