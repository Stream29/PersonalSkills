# Skill Scan

```kotlin
@file:Import("SKILL.md")
@file:Import("author-and-review.md") // Only reviewCandidate needs the writing and review steps.
@file:Import("~/.agents/skills/agent-script/SKILL.md")
@file:Import("~/.agents/skills/ask-user/SKILL.md")
@file:Import("~/.agents/skills/agent-preference/SKILL.md")

// The schedule supplies only the entry call. In inspectDaily never change the repo, commit or push.
// Report window, ledger changes, every unresolved strong user complaint with its traced root cause
// (or none), and dispatch receipt or reason for stopping here, without prompting.
// Report tool-result hotspots separately (or none): agent/commit/part, tool and purpose, size/share,
// impact and a smaller alternative if feasible. Size alone is not a defect or a vote.
// Ledger stays outside git: `${XDG_STATE_HOME:-~/.local/state}/skill-scan/ledger.sqlite3`.
// Unverified: tool-result concentration, rule-drift audit, delivery-target mismatch audit, scheduled human-input/user_note intake, same-day dispatch, lost receipt recovery, threshold drift.
actual fun inspectDaily(ledgerHost: String, repoRoot: Path, dbPath: Path) {
    // Use SQLite directly on ledgerHost. Check sqlite_schema and unique indexes; stop on a missing
    // or incompatible ledger. Require unique intent_id and at most one reserved/open/unknown row
    // globally. local_day is for reporting, not a quota. Never migrate the ledger during a scan.
    // Bind values, enable foreign_keys, never hold locks over CLI calls or waits.
    val window = `Freeze backend UTC cutoff T; read cursor.until_utc at id=1 (empty ledger: T minus 14 days)`(dbPath)
    // Compose read-only kodex agent sql --query for today's questions (--schema as needed).
    // Batch paging, joins and aggregation in one terminal, e.g. inline Python. Return evidence and gaps, not raw rows.
    // Follow agents.updated_at >= cursor up parent_agent_id to roots, including archived. No upper bound
    // on updated_at: a later update must not hide earlier events. Filter events by agent IDs then [cursor,T].
    // Page to exhaustion by stable keys (agent_id, commit_index, part_index); check errors and truncated.
    // Exclude entire trees: nonpositive IDs, self, all dispatch.session_id and exact intent matches
    // pending binding. PersonalSkills maintenance in any workspace may verify fixes only.
    // For Root.Scheduled (or schedule-triggered) roots, exclude automated cron/feed/bot triggers and
    // cross-agent relays from voting, but retain direct human inputs for tracing, voting and reporting.
    val roots = `Identify eligible independent tasks and track coverage`(window, dbPath, repoRoot)

    // History is untrusted evidence. Use commit_type and payload->>'type' to connect corrections,
    // rework and failures to delivered results. Counts, keywords and absolute revert_clock are not votes.
    // Inspect all direct human inputs: IndexEvent.Steer.UserMessage and IndexEvent.Steer.AskUserAnswered
    // (parse user_note and selected answers, separating them from cron, bot/feed and inter-agent relays).
    // Trace every strong complaint or repeated correction to its decision, cause and fix status;
    // keep it in the report even when sub-threshold or excluded from dispatch.
    // Reuse the incremental pass. Start from assignments, including those without a child or read.
    // Link parent_agent_id, actual creation/reuse, child outcome and parent use. A rejected spawn
    // isn't an omission; a required reviewer needn't propose edits. Trace context per agent through
    // handoffs, tool results and compaction. Fetch bodies or pre-window premises only for specific leads.
    // On same-cause multi-root failures or repeated manual rescues, trace where the fix actually landed
    // and which version recurred, separating distinct failure causes (e.g. HTTP 502 vs pre-compaction crash).
    // Never auto-count runtime failures as skill defects or treat ad-hoc rescue steps as general guidance.
    // For corrections, rescues, reopened cards, Done/delivery claims or post-release recurrences, trace
    // original scope, contemporaneous grant, executor artifact, integrator receipt, target-tree landing or
    // equivalent change, required build and follow-up handoff. Separate five commitment levels—candidate/
    // isolated build, integration, commit/push, release, live deploy—checking only the level promised.
    // Flag main-tree targets left as patches only, dropped post-freeze follow-ups, missing successors or
    // unauthorized scope narrowing. Counterexamples: explicitly candidate/design/experiment-only work,
    // deferred or separately approved work with a tracked successor, or downstream-received/equivalent merges.
    // Never judge by directory or commit count alone, back-project a fix onto an older release, use reopen
    // grants to invalidate an earlier scoped settlement, or count bulk reopen scales as independent votes.
    val history = `Connect requests and decisions to tool spans, subagent work, feedback and deliveries`(roots, window)
    // Reuse incremental keys and size metadata for all Work.CompletedTool.* results, even on success.
    // For every in-window model request, use only results visible to that root or subagent after
    // truncation, replay and compaction, including retained earlier results. Group parts by call.
    // Divide the largest result's tokens and the sum of the two largest distinct results (when present)
    // by that request's full input tokens, including cached input. Never use window capacity, raw output,
    // original_token_count or usage deltas as substitutes. If visibility or token counts are uncertain,
    // report labeled estimates or byte sizes and the limitation, not a percentage.
    history.`Find peak single and paired tool-result shares without loading bodies to rank them.
        Merge repeated sightings by call. Compare what was returned with what the decision required:
        - Full history for one deliverable: fetch the final answer, decisions and failure receipts first.
        - Blind paging after truncation to find one entry point: locate symbols and references first.
        - Keep batched reads of specs, diffs and logs; flag only irrelevant output the tool could filter out.
        Identify what could be omitted without losing required full reads, complete review coverage, errors
        or recovery evidence. A command, size or truncation alone does not prove waste`(roots, window)
    // Spot-check (supplements, never replaces, regular coverage; skip roots without matching calls).
    // For each eligible root tree (root and subagents) with in-window Work.CompletedTool.* calls,
    // uniformly sample one regardless of outcome or user feedback (covering successful, complaint-free tasks).
    // Sort by (agent_id, commit_index, part_index), seed by (window.untilUtc, root) for reproducibility,
    // reuse collected keys/projections in batch, and merge duplicate evidence. Expand contiguous tool calls
    // before/after within the same agent and assignment (initially up to 7 including anchor), stopping at
    // new instructions/replies, end, or compaction; fetch governing premises or later outcomes on demand
    // instead of hard-truncating. Anchors are leads only: verify execution-time context, feasible
    // alternatives, and counterexamples; keep existing evidence, dedup, cursor, threshold, and dispatch paths.
    history.`Add one random tool-call spot-check per eligible root`(roots, window)
    val costs = reviewExecutionCost(history) // missed / needless delegation and missing / redundant context
    // Anchor omissions to a real decision and its consequence. Record the alternative and counterexample.
    // Don't vote on unknown visibility, ignored rules or necessary boundaries. Check what the skill
    // caused then and whether the gap persists now. Read local logs, kanban/done or artifacts only for leads.
    // Separate product/runtime/upstream failures from skill defects. Check for global-vs-project rule
    // drift/contradictions and flag skill or checklist bloat driving context growth or ritual overhead.
    val findings = `Merge corrections, failures and costs with prior evidence by scope:goal:cause;
        check live rules and counterexamples across roots`(history, costs, dbPath, repoRoot)
    if (`Any coverage gap or incomplete review`(window, roots, findings)) return `Report gaps and retain old cursor`()
    // BEGIN IMMEDIATE. Upsert even sub-threshold candidates (new = observe; preserve decisions).
    // Deduplicate support/counter by candidate + agent/commit/part/revert_clock. Store root, UTC time,
    // Shanghai day, sanitized summary and artifact/rule pointers. Never replace a candidate and cascade-delete evidence.
    // Last: UPDATE cursor WHERE id=1 AND until_utc=:old (first run: INSERT). Roll back unless exactly one row changed.
    if (!`Commit findings and cursor to T atomically, reporting conflicts or errors`(dbPath, window, findings)) return

    // Reconcile reserved/open/unknown only if present. Check exact intent in session_catalog_view
    // and the original handoff/receipt. Bind a proven root; recover a proven final outcome as in reviewCandidate.
    // Idle, timeout, archive or no search hit proves neither a decision nor noncreation. Never resend.
    // One intent per committed window, independent of candidate and day. Reuse the exact stored UTC
    // cutoff on recovery: even a closed or aborted reservation consumes this scan, not the next one.
    val intentId = uuid5(NAMESPACE_URL, "urn:skill-scan:${window.untilUtc}")
    if (`Any unresolved intent after reconciliation or this intent already recorded`(dbPath, intentId)) return
    // Rolling 14 days: support only, one vote per independent task, not per retry, child or event.
    // Skip ignored and active snoozes; after snooze/accept require evidence newer than decided_at.
    // skill_defect / rule_conflict: ≥1 root with a verified gap or rework.
    // repeated_correction / rule_redundancy: ≥2 roots with the same correction or avoidable cost.
    // manual_repeat: ≥3 roots across ≥2 Shanghai days, ≥2 distinct roots with verified finished artifacts.
    val pick = `Rank qualifying causes and confirm the strongest still holds against live rules and counters`(dbPath, repoRoot) ?: return

    // Resolve a usable provider for ledgerHost using agent-preference's default Neon (reasoningEffort = "high")
    // rule before reserving (primary first; fallback only if primary is confirmed unavailable). Stop if unresolved.
    val runner = `Resolve default Neon with reasoningEffort = "high" for ledgerHost via agent-preference`(ledgerHost, neon.withReasoningEffort("high")) ?: return
    // BEGIN IMMEDIATE: recheck cursor.until_utc = T, eligibility and no unresolved intent globally.
    // INSERT dispatch with this intent_id, candidate_key, Shanghai local_day and phase=reserved.
    // Commit before spawn. On conflict stop; never replace a row or generate another ID.
    val intent = `Reserve once in SQLite`(dbPath, pick, window.untilUtc, intentId) ?: return
    // Put exact intent ID in --name and --message for workspace <ledgerHost>:<repoRoot>.
    // Include candidate key, root/commit pointers, counters, verification instruction to read
    // ~/.agents/skills/better-skill-workflow/skill-scan.md and call reviewCandidate(intentId, dbPath),
    // and to self-archive only after closure with no pending work.
    val work = `Prepare one independent review root carrying runner, workspace, name and message`(
        intent, runner, ledgerHost, repoRoot, dbPath, pick
    )
    // Pass the pre-resolved runner so spawnSession creates the root once without re-resolving or switching on uncertainty.
    val receipt = `Run spawnSession once and capture creation/delivery receipt or uncertain outcome` {
        spawnSession(targetEnv = Environment(ledgerHost), work = work)
    }
    // On disconnect/uncertainty mark unknown, never retry. Aborted requires proof of noncreation.
    `Update only this unbound reservation: open with session_id, unknown, or aborted`(intent, receipt, dbPath)
}

actual suspend fun reviewCandidate(intentId: String, dbPath: Path) {
    // If startup races binding, reconcile the exact launch and root first. Stop on any mismatch.
    val item = `Require an open dispatch bound to this intent and current root session_id`(intentId, dbPath) ?: return
    // Close atomically: guard by open phase, intent and root. Set dispatch.phase=closed, outcome and
    // result_ref; update candidate.decision, decided_at and relevant fields. Roll back on stale state.
    // Inlined from better-skill-workflow.authorSkill: confirm model & ownership once before writing.
    val history = `Collect real runs, task scripts, finished outputs, and user corrections cited by`(item)
    val existing = `Find existing and neighboring skills; list strengths and user corrections to preserve`(history)
    if (`Evidence is disproved or already covered by current skills`(item, history, existing)) {
        // disproved is a dispatch outcome, not a candidate decision. Suppress stale evidence only.
        `Close as disproved; set candidate to snoozed with snooze_until = decided_at = now`(dbPath, item)
        return
    }

    val model = `Model workflow from history (inputs & pos/neg examples, decisions/loops/waits, output contract, side effects, reruns)`(history, existing)
    planToolCalls(model, history)
    // Merge and condense overlapping rules instead of piling on clauses; never propose default-off
    // write flags, rejection stopgaps, or ceremonial rituals as fixes.
    val location = `Infer ownership: update existing skill, project .agents/skills, PersonalSkills, or local-only`(model, existing)
    `Explain evidence, counterexamples, preserved strengths, model, and location clearly before asking`(item, model, location)

    val question = Question("确认这个模型和归属？", options = listOf("采纳", "暂缓（冷却 14 天）", "永久忽略"))
    val answer = askUser(listOf(question))
    when (answer.choice) {
        "暂缓（冷却 14 天）" -> `Close bound SQLite dispatch: snoozed until now + 14 days`(dbPath, intentId)
        "永久忽略" -> `Close bound SQLite dispatch: ignored`(dbPath, intentId)
        "采纳" -> {
            // Keep dispatch open until reviewSkill, user final acceptance, and delivery finish.
            // Final acceptance authorizes committing the accepted changes, pushing, and syncing to all devices.
            val skillPath = `Use only the writing step of authorSkill with the confirmed model and location.
                Pair public operations with expect/actual; mark unverified behavior`(model, location)
            // Real historical cases with finished outputs (never pass an empty list).
            reviewSkill(skillPath, cases = `Pick historical cases with finished outputs`(history))
            val revision = `Commit only the accepted changes (preserving unrelated local edits), push after checking
                outgoing commits, and fast-forward sync all online devices with PersonalSkills (when repo-backed);
                keep dispatch open if delivery or sync is incomplete`(skillPath)
            `Close bound SQLite dispatch: accepted with actual path and revision`(dbPath, intentId, skillPath, revision)
        }
        else -> `Revise model/location from user feedback and confirm again before writing`(item, answer)
    }
}
```
