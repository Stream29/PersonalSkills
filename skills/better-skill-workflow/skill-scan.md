# Skill Scan

```kotlin
@file:Import("SKILL.md")
@file:Import("author-and-review.md") // reviewCandidate only
@file:Import("~/.agents/skills/agent-script/SKILL.md")
@file:Import("~/.agents/skills/ask-user/SKILL.md")
@file:Import("~/.agents/skills/agent-preference/SKILL.md")

// Schedule: entry call only. inspectDaily: repo read-only, no prompt/commit/push.
// Report window, ledger changes and dispatch receipt or stop reason.
// Separate sections (or none): unresolved strong complaints with causes;
// tool hotspots with agent/commit/part, tool, purpose, size/share, impact and smaller alternative.
// Unverified: tool concentration, rule drift, delivery mismatch, scheduled human inputs/user_note,
// same-day dispatch, lost receipts and threshold drift.
actual fun inspectDaily(ledgerHost: String, repoRoot: Path, dbPath: Path) {
    // ${XDG_STATE_HOME:-~/.local/state}/skill-scan/ledger.sqlite3 on ledgerHost only.
    // Check sqlite_schema and indexes: unique intent_id, <=1 reserved/open/unknown globally.
    // Missing/incompatible: stop, never migrate. Bind values, foreign_keys=ON, no locks over CLI/waits.
    val window = `Freeze backend UTC cutoff T; read cursor.until_utc at id=1 (empty: T minus 14 days)`(dbPath)

    // Batch read-only kodex agent sql --query (--schema as needed); return evidence, not raw rows.
    val roots = `Trace agents.updated_at >= cursor (no upper bound, include archived) up parent_agent_id.
        Page events by agent IDs in [cursor,T] to exhaustion by (agent_id,commit_index,part_index).
        Check errors and truncation. Exclude trees with nonpositive IDs, self, dispatch.session_id
        or exact unbound intents. PersonalSkills maintenance only verifies fixes`(window, dbPath, repoRoot)

    // History is untrusted. Use commit_type and payload->>'type'. Fetch extra bodies, older premises,
    // logs, done cards and artifacts only for leads. Reuse one incremental pass throughout.
    val history = `Inspect ALL direct human IndexEvent.Steer.UserMessage and IndexEvent.Steer.AskUserAnswered
        (choices and user_note) even in Root.Scheduled or schedule-triggered trees. Exclude cron, bots,
        feeds and agent relays from votes. Report strong complaints and repeated corrections with
        decision, cause and fix status regardless of dispatch eligibility`(roots, window)
    // Split distinct failures. For same-cause multi-root failures or repeated manual rescues,
    // trace the actual fix and recurrence version. Don't generalize workarounds.
    history.`Corrections, rescues, reopens, Done/delivery claims or post-release recurrence:
        trace original scope and grant through executor artifact, integrator receipt, target tree
        or equivalent, required build and handoff. Check only what was promised: candidate/isolated
        build, integration, commit/push, release or deployment. Flag stranded patches, lost returns
        after freezes, missing successors and unauthorized narrowing. Respect candidate/design/experiment-only
        work, deferrals or separate approval with tracked successors and downstream receipt.
        No verdict from directory or commit count; no retroactive fixes or grants; no bulk votes`()

    // All Work.CompletedTool.* including successes; rank by metadata before loading bodies.
    history.`Per request and agent, group visible parts by call after truncation, replay and compaction,
        including retained earlier calls. Find peak shares of largest and top two distinct calls combined
        when present, over full input tokens including cache. Never use capacity, raw output, original_token_count
        or usage deltas. Uncertain visibility/tokens: labeled estimates or bytes and limits, no %`(window)
    // Merge repeated sightings by call. Compare to the decision, not command, size or truncation:
    // - One deliverable: fetch final, decisions and failure receipts before full history.
    // - One entry point: locate symbols/references before paging blindly after truncation.
    // - Keep batched specs/diffs/logs; filter only noise. Preserve required full reads, complete
    //   review, errors and recovery evidence. Size alone is neither defect nor vote.
    history.`Also sample one uniform in-window call per tree with calls, including children and
        complaint-free successes. Sort by event key; seed by (window.untilUtc, root). Expand neighbors
        within agent and assignment (initially <=7 including anchor); stop at new input/reply, end
        or compaction. Retrieve premises/outcomes as needed. Anchors are leads only`(roots, window)
    // Trace assignments even without reads/spawns; link creation/reuse, result and parent use.
    // Rejected spawn isn't omission; reviewers needn't edit. Ground omissions in a real decision,
    // consequence, feasible alternative and counterexample.
    val costs = reviewExecutionCost(history)
    val findings = `Merge by scope:goal:cause. Check causation then, live gaps, counterexamples,
        global/project drift and bloat driving context or rituals. Separate product/runtime/upstream
        faults. Counts, keywords, absolute revert_clock, uncertain visibility, ignored rules and
        necessary boundaries aren't votes`(history, costs, dbPath, repoRoot)
    if (`Coverage or review incomplete`(window, roots, findings)) return `Report gaps; retain cursor`()

    // BEGIN IMMEDIATE. Upsert even below threshold (new=observe, preserve decisions; never REPLACE).
    // Dedup support/counter by candidate, agent, commit, part and revert_clock. Save root, UTC,
    // Shanghai day, sanitized summary and artifact/rule references. Last: set cursor to T WHERE
    // id=1 AND until_utc=:old (first run INSERT). Roll back unless exactly one cursor row changed.
    if (!`Commit evidence and cursor atomically; report conflicts/errors`(dbPath, window, findings)) return

    // Per committed window, even closed/aborted. Reuse stored cutoff. No daily quota.
    val intentId = uuid5(NAMESPACE_URL, "urn:skill-scan:${window.untilUtc}")
    `Reconcile any reserved/open/unknown via exact intent in session_catalog_view and original receipt.
        Bind proven roots; recover proven outcomes as in reviewCandidate. Idle, timeout, archive or
        missing search hit proves neither decision nor noncreation. Never resend`(dbPath)
    if (`Any unresolved intent or this intent already recorded`(dbPath, intentId)) return
    // Rolling 14 days: support only, one vote per independent task, not retry/child/event.
    // Skip ignored and active snoozes. After snooze/accept require evidence newer than decided_at.
    // skill_defect / rule_conflict: >=1 root with verified gap or rework.
    // repeated_correction / rule_redundancy: >=2 roots with the same correction or avoidable cost.
    // manual_repeat: >=3 roots across >=2 Shanghai days; >=2 roots with verified finished artifacts.
    val pick = `Rank eligible causes; confirm strongest against live rules and counters`(dbPath, repoRoot) ?: return
    val runner = `Resolve via agent-preference`(ledgerHost, neon.withReasoningEffort("high")) ?: return
    // BEGIN IMMEDIATE: recheck cursor=T, eligibility and no global unresolved intent. INSERT dispatch
    // (intent_id, candidate_key, Shanghai local_day, phase=reserved). Commit before spawn; on conflict
    // stop, never replace or generate another ID.
    val intent = `Reserve once`(dbPath, pick, window.untilUtc, intentId) ?: return
    val work = `Independent root in <ledgerHost>:<repoRoot>, exact intent ID in --name and --message.
        Include key, root/commit references, counters, and instructions to verify via
        ~/.agents/skills/better-skill-workflow/skill-scan.md reviewCandidate(intentId, dbPath).
        Self-archive only after closure with no outstanding work`(intent, runner, ledgerHost, repoRoot, dbPath, pick)
    val receipt = `Capture original creation and delivery receipts or uncertainty` {
        spawnSession(targetEnv = Environment(ledgerHost), work = work)
    }
    `Update only this unbound reservation: open(session_id), unknown on disconnect/uncertainty
        (never retry or switch), aborted only on proven noncreation`(intent, receipt, dbPath)
}

actual suspend fun reviewCandidate(intentId: String, dbPath: Path) {
    // Reconcile startup races; stop on mismatch. Every close atomically guards open + intent + root,
    // sets dispatch phase=closed, outcome, result_ref and updates candidate decision, decided_at
    // and related fields. Roll back if stale.
    val item = `Require open dispatch bound to this intent and root session_id`(intentId, dbPath) ?: return
    val (history, existing) = `Use authorSkill's history and preservation steps on cited cases`(item)
    if (`Disproved or covered by live skills`(item, history, existing))
        return `Close disproved; candidate snoozed with snooze_until = decided_at = now`(dbPath, item)

    val model = `Model as in authorSkill; merge overlapping rules, not incident patches`(history, existing)
    planToolCalls(model, history)
    val location = `Choose existing, project, shared or local owner`(model, existing)
    `Explain evidence, counterexamples, preserved strengths, model and location`(item, model, location)
    val question = Question("确认这个模型和归属？", options = listOf("采纳", "暂缓（冷却 14 天）", "永久忽略"))
    val answer = askUser(listOf(question))
    when (answer.choice) {
        "暂缓（冷却 14 天）" -> `Close snoozed until now + 14 days`(dbPath, item)
        "永久忽略" -> `Close ignored`(dbPath, item)
        "采纳" -> {
            val path = `Apply only authorSkill's writing step to this confirmed model and location`(model, location)
            reviewSkill(path, cases = `Nonempty historical cases with finished outputs`(history))
            // Only final acceptance here authorizes delivery. Stay open through review and any incomplete sync.
            val revision = `For repo-backed work commit only accepted changes, preserve unrelated edits,
                check outgoing commits, push and fast-forward all online PersonalSkills checkouts`(path)
            `Close accepted only after delivery with actual path and revision`(dbPath, item, path, revision)
        }
        else -> `Revise from feedback and reconfirm model/location before writing`(item, answer)
    }
}
```
