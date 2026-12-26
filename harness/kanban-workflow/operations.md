# Kanban Operations

```kotlin
// Match the assignment, not the next phase. Read just the selected guides and the imports they call.
// Watching is opt-in. Enqueue does not authorize execution. See delivery.md for Git grants.

// actual: cards.md
// New work, explicit Draft promotion and single-card planning.
expect fun promoteDraftItem(draftFile: Path = Path("kanban/Draft.md"), item: DraftItem): Task
expect suspend fun planAndEnqueue(task: Task)

// actual: execution.md
expect fun runExecutableTask(task: Task)
expect fun Task.isReady(): Boolean
// For the authorized owner holding the stable card lock only.
expect fun claimExecutableTask(task: Task): Boolean
expect fun runActiveTask(task: Task)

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
expect fun reviewTarget(repository: Path, target: ReviewTarget, firstSeat: Agent = neon): Review

// actual: planner.md
expect suspend fun advanceDiscussions(board: Path, watch: Boolean = false)

// actual: review.md
// Bound decision dialogue only.
expect suspend fun reviewIssue(issue: Task)

// actual: worker.md
expect suspend fun consumeExecutableQueue(board: Path, watch: Boolean = false)

// actual: supervisor.md
expect fun supervisePipeline(board: Path)
```
