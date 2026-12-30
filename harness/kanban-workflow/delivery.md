# Kanban Git Delivery

```kotlin
@file:Import("SKILL.md")

// All writers, including direct edits: save state and repair links before a code commit, handoff,
// extended wait, blocked exit or closure. Batch related cards; never commit per /*PC*/ edit or watcher tick.
// Children hand off saved revisions. One delivery owner serializes Git per checkout outside short write locks.
actual fun syncBoardChanges(vararg cards: Task) {
    if (cards.isEmpty()) return
    // Code commit authorization includes the corresponding board changes, even in the parent repo.
    // No second prompt. Explicit limits win. Board-only work needs its own grant; enqueue is not a Git grant.
    val work = `Match these cards and child handoffs by board, stable filename and saved revision, including interrupted deliveries`(cards)
    if (`No Git-backed board for this delivery`(work)) return
    `Reuse confirmed receipts; inspect Git history, index and worktree only for new operation premises, conflicts or unsettled effects (include new cards, both paths of moves and required link edits)`(work)
    if (`Authorized edits remain`(work)) {
        // Isolate owned hunks and preserve unrelated staged and unstaged work. Stop on drift or mixed ownership.
        // Keep hotfixes based on the live release commit; never bundle unrelated unclosed features or half-finished refactors into one release commit.
        // The board grant does not cover submodule pointers, checklists or other cards.
        if (`Preparing the matching code commit in this checkout`(work)) {
            `Commit the authorized code and saved board changes together once`(work)
        } else {
            // Separate board repo, already committed code, later phase move or explicitly authorized board-only work.
            if (`A required code commit is missing or uncertain`(work))
                return `Keep the dependent board edits local and hand off the missing receipt and paths`(work)
            `Commit only the board delta in its own checkout; cite confirmed code SHAs when applicable`(work)
        }
        `Use the commit result when the prepared scope and receipt bind the resulting tree to the authorized edits. On hook rewrites or missing scope facts, read only the affected commit details`(work)
    }
    // Check even on a clean tree for a later push request. Commit permission never grants push.
    if (`Push authorized for this delivery and target`(work)) {
        `Check each target ref and outgoing range. Stop on unrelated commits or divergence; never force.
            Push only missing authorized commits. Use a conclusive result for the intended remote and ref.
            Resolve missing or partial ref outcomes before dependent delivery`(work)
    }
    // On failure or an unknown receipt, reconcile before resuming only the missing step. Never replay the task.
    `Use the existing handoff for changed status only: card revision, pending paths, commit SHA and verified remote per repo`(work)
}
```
