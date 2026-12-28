# Kanban Operations

```kotlin
// Match the assignment, not the next phase. Read just the selected guides and the imports they call.
// Watching is opt-in. Planner hands off settled cards; a mandated Worker executes within its delegation. See delivery.md for Git grants.

// actual: cards.md
// New work and explicit Draft promotion.
expect fun promoteDraftItem(draftFile: Path = Path("kanban/Draft.md"), item: DraftItem): Task

// actual: execution.md
// One assigned card, including recovery. Readiness is not authority.
expect suspend fun runExecutableTask(task: Task)
expect fun Task.isReady(): Boolean

// actual: delivery.md
// All board writers, including direct edits and interrupted handoffs.
expect fun syncBoardChanges(vararg cards: Task)

// actual: pipeline.md
expect fun selectPipelineEntries(work: Work): List<Pair<Path, String>>

// actual: producer.md
// Plan edits and deliveries from the project's change feed.
expect suspend fun produceChanges(board: Path, watch: Boolean = false)

// actual: issue-scan.md
// Choose one behavior only when asked. A specified PR, card or delivery goes to reviewTarget.
expect fun scanNextBehavior(repository: Path, board: Path, history: Path)
expect fun reviewTarget(repository: Path, target: ReviewTarget): Review

// actual: planner.md
// Single-topic Planning in this conversation, including replies and revisions.
expect suspend fun planAndEnqueue(task: Task)
// Queue Planner only.
expect suspend fun advanceDiscussions(board: Path, watch: Boolean = false)

// actual: review.md
// Bound decision dialogue only.
expect suspend fun reviewIssue(issue: Task)

// actual: worker.md
expect suspend fun consumeExecutableQueue(board: Path, watch: Boolean = false)

// actual: supervisor.md
expect fun supervisePipeline(board: Path)
```
