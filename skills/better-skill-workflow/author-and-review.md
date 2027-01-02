# Author and Review Skills

```kotlin
@file:Import("SKILL.md")
@file:Import("~/.agents/skills/agent-script/SKILL.md")
@file:Import("~/.agents/skills/ask-user/SKILL.md")

actual fun planToolCalls(model: Workflow, history: History) {
    val costs = reviewExecutionCost(history)
    // Optimize total cost to a correct result. A role or session needn't be a skill.
    `Map callers including schedules, handoffs and recovery. Group related intents; allow
        multiple matches. Reuse an existing skill or add SKILL.md only for independent discovery.
        Keep one implementation per operation without moving target selection. Known callers
        can use a guide directly; model-only entries load the declaration index on demand.
        Keep descriptive filenames. Specify only non-obvious delegation, inputs and returns`(model, costs)
    `Prefer existing tools. Teach evidence, relationships and pitfalls for dynamic queries.
        Bundle scripts only for stable gains over maintenance demonstrated by real runs.
        Batch reliable steps, reuse results and pipe deterministic branches locally; return
        evidence and errors, not rows. Separate judgment, approval, external waits, tool
        limits and recovery boundaries, not every data dependency`(model, history)
}

actual suspend fun authorSkill(userIntent: String): Path {
    // Sources include ~/.gemini/antigravity*/brain/*/.system_generated/logs, ~/.codex/sessions, kanban/done.
    val history = `Collect real conversations, scripts, corrections and finished outputs`(userIntent)
    val existing = `Find the current skill and neighboring styles. Preserve strengths and user corrections`(userIntent)
    val model = `Model selection from positive and negative examples; inputs, decisions, loops and waits;
        outputs (location, source-based names such as publish date, unread/archive state);
        source and external effects; reruns after success or partial failure`(history)
    planToolCalls(model, history)
    val location = `Choose project/shared/local owner and entries. Keep internal steps
        with the owning workflow, including project documents`(model, userIntent, existing)
    `Explain the background, model and location`(model, location)
    val confirmed = askUser(listOf(Question("Is this workflow and location right?")))
    require(confirmed.accepted)

    // Keep established names; new names short and distinctive. Describe independent triggers
    // in user terms, not steps or the name again. Add boundaries/aliases only for likely misses.
    // AgentScript with comments inside code, one function per case. Follow agent-script exports;
    // no skill-named wrapper or unused scaffolding. Spell out only likely mistakes.
    // Merge overlapping rules, not incident clauses. Never substitute default-off write flags,
    // rejection stopgaps or rituals for fixes. Keep constraints as narrow as stated; leave
    // authority with its owner, not capability guides. Mark untried behavior unverified.
    // Never edit the user's own text unless asked.
    val path = `Write confirmed entry and internal guides`(model, location, confirmed)
    reviewSkill(path, cases = `Choose past cases with finished outputs`(history))
    return path
}

actual suspend fun reviewSkill(skillPath: Path, cases: List<Case>) {
    do {
        `Test discovery only: give a fresh child just requests and all name/description pairs.
            Include indirect and combined intents and near misses. Never execute probes.
            Fix missing/extra matches, trim redundant wording and retest blind`(skillPath, cases)
        `Audit public declarations in entry and all guides, even unmarked files, per agent-script.
            Match expect and actual both ways by file and full signature including ordered names
            and types. Reject bare, stray, duplicate or missing exports and defaults on actual.
            Resolve imports in checkout and shared install. Check defaults and call shapes against
            direct and model-selected callers`(skillPath)
        val runs = cases.map { case ->
            val run = `Fresh child per case, no target hints or preloaded guides. Replay via
                discovery or explicit path. Run safe steps; stub and record irreversible effects.
                Desk-check history only when even safe steps cannot run`(case)
            `Verify entry, function, target, missing or needless context. Flag wording that
                makes agents skip allowed work or seek needless permission`(run, skillPath)
            val output = `Compare selection, content, naming, location and effects`(run, case.reference)
            output to reviewExecutionCost(`Match trace to historical decisions`(run, case))
        }
        `Fix regressions and avoidable costs caused by the skill or gaps. Across entry and guides
            cut optional steps or comments only if contract, results and cost hold; recheck affected
            pairs. Before retirement verify every caller including schedules and recovery, even
            outside these cases. Keep unverified paths working`(skillPath, runs)
        `Present comparisons and unverified paths before asking`(runs)
        val feedback = askUser(listOf(Question("Does the skill meet your requirements?")))
    } while (!feedback.accepted)
}
```
