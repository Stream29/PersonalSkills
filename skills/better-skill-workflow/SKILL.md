---
name: better-skill-workflow
description: Write or review agent skills, fix missed or false triggers, or scan Kodex sessions for recurring workflow problems (skill-scan).
---

# Better Skill Workflow

```kotlin
// actual: author-and-review.md
expect fun planToolCalls(model: Workflow, history: History)
expect suspend fun authorSkill(userIntent: String): Path
expect suspend fun reviewSkill(skillPath: Path, cases: List<Case>)

// actual: skill-scan.md
// Session history scans and their reserved reviews only.
expect fun inspectDaily(ledgerHost: String, repoRoot: Path, dbPath: Path = defaultLedgerPath())
expect suspend fun reviewCandidate(intentId: String, dbPath: Path = defaultLedgerPath())

// actual: SKILL.md
expect fun reviewExecutionCost(history: History): List<Finding>

// Start from the work owed, even when there was no spawn, read or complaint.
actual fun reviewExecutionCost(history: History): List<Finding> {
    val decisions = `Trace each requirement to the responsible agent, options and inputs available
        at decision time, then to the result, its use and any rework`(history)
    // Respect user choices, roles, required independent review and actual runner availability.
    `Compare local work, resuming the owner and a scoped subagent under the applicable agent-preference.
        Look for missed delegation (e.g. bulk investigation crowding out the parent) and needless
        delegation (e.g. a relay or duplicate with no independent value)`(decisions)
    // Check what this agent saw, not what another agent read. Account for injection, handoffs,
    // changed revisions and compaction. No read event or citation alone proves nothing.
    `Match required facts and rules to the context actually delivered before each decision.
        Identify redundant loads and missing prerequisites; distinguish visible but ignored guidance`(decisions)
    `Check whether permission wording caused skipped work or needless requests for approval`(decisions)
    // Determine the actual owner before loading owner-specific context. Do not force-merge necessary
    // boundaries (e.g. explicit judgment/approval, real external waits, recovery, independent review)
    // or treat call counts or truncation alone as inefficiency.
    `Check calls split across turns when one terminal suffices, oversized returns filterable or
        summarizable in-tool, repeated reads or pointless polling, wrong project tool entrypoints
        causing retries, and avoidable scripts`(decisions)
    // Count parent and child inputs, outputs, coordination and repairs. Use measured usage when
    // available; otherwise cite concrete work added or avoided, not invented token savings.
    return `Show the consequence and a lower-cost path to a correct result preserving permissions,
        independence, useful parallelism, outputs, errors and recovery, or mark unverified`(decisions)
}
```
