---
name: better-natural-language-workflow
description: Use when creating, editing, or reviewing any natural language text, including human-facing replies, comments, explanations, docs, and AI-facing skills, rules, prompts, or task scripts.
---

# Better Natural Language Workflow

Use refinement while writing. Select review passes for an assigned text review.

```kotlin
// actual: SKILL.md
expect fun refineForHuman(text: NaturalLanguageText, reader: HumanReader): NaturalLanguageText
expect fun refineForAi(text: NaturalLanguageText, agent: TargetAgent): NaturalLanguageText
expect fun reviewLinearAttention(text: NaturalLanguageText, scope: Scope = text.fullScope)
expect fun ablateText(text: NaturalLanguageText, scope: Scope = text.fullScope)
expect fun reviewChanges(text: NaturalLanguageText, sources: Sources, confirmedIntent: Intent, scope: Scope = text.fullScope)
expect fun reviewWholeText(text: NaturalLanguageText, scope: Scope = text.fullScope)
expect fun convergeTextReview(
    text: NaturalLanguageText,
    reviewPass: (NaturalLanguageText) -> Unit,
): NaturalLanguageText

/** For text read by humans (replies, PR comments, explanations, docs). */
actual fun refineForHuman(text: NaturalLanguageText, reader: HumanReader): NaturalLanguageText {
    val knownContext = `Identify what reader already knows or sees in their immediate context`(reader, text)
    val concerns = `Sort out reader's actual focus, questions, and decision points`(reader, text)

    text.`remove redundant narration of knownContext`(knownContext)
    // Prefer short unordered-list items over large paragraphs.
    // Avoid bold by default. When emphasis is necessary, bold only the essential words.
    text.`structure and focus response around concerns`(concerns)
    return text
}

/** For text read by AI agents (skills, AGENTS.md rules, prompts, task scripts). */
actual fun refineForAi(text: NaturalLanguageText, agent: TargetAgent): NaturalLanguageText {
    val trajectory = `Consider agent's actual execution trajectory, tool habits, and failure modes`(agent, text)
    text.`verify and adjust text so agent can work effectively from it without guessing or skipping steps`(trajectory)
    return text
}

/** Dedicated pass for human linear attention; keep author voice intact. */
actual fun reviewLinearAttention(text: NaturalLanguageText, scope: Scope) {
    for (passage in text.`prose, lists, diagram labels, and table cells in`(scope)) {
        // - split stacked or nested clauses only when they force backtracking (keep natural Chinese order)
        // - replace opaque coined shorthand (e.g. "直拼", "防脑裂", "连即推") with plain words, keeping real identifiers and clear colloquialisms
        // - where prescriptive rules lack why for the reader, add concise grounded causes/purposes from sources (skip summaries, descriptions, and intentionally terse notes)
        // - remove decorative bolding (especially `- **Label**: ...` bullets) unless emphasis is truly necessary
        passage.`rewrite along a cold reader's linear focus flow`()
    }
}

/** Remove bloat while keeping useful info, rationale, voice, and linear readability. */
actual fun ablateText(text: NaturalLanguageText, scope: Scope) {
    for (passage in text.passagesIn(scope)) {
        val shortened = `Try removing or shortening without adding non-actionable negative statements`(passage)
        // Prefer linear clarity and authentic tone over byte count; preserve review/placeholder markers (e.g. FIXME:).
        if (shortened.`preserves info, causes/purposes, author voice, markers, constraints, and clarity`()) {
            passage.replaceWith(shortened)
        }
    }
}

/** Verify factual accuracy and intent alignment of edits against sources. */
actual fun reviewChanges(text: NaturalLanguageText, sources: Sources, confirmedIntent: Intent, scope: Scope) {
    for (change in text.`additions, deletions, and wording changes in`(scope)) {
        if (change.hasFactualUncertainty) `Investigate against sources`(change, sources)
        if (change.hasUnclearIntent) `Ask user to clarify intent`(change)
        change.`verify against sources and confirmedIntent`(sources, confirmedIntent)
        change.`preserve meaning and distinguish facts, assumptions, proposals, and confirmed decisions`()
    }
}

/** Check global structure, terminology, and coherence across the whole document. */
actual fun reviewWholeText(text: NaturalLanguageText, scope: Scope) {
    `Read the whole text`(text)
    text.`check section responsibilities, ordering, terminology, and consistency`()
    text.`merge redundant material, move misplaced content, and remove superseded statements in`(scope)
}

/** Converge the assigned text review within its scope. */
actual fun convergeTextReview(
    text: NaturalLanguageText,
    reviewPass: (NaturalLanguageText) -> Unit,
): NaturalLanguageText {
    `Use the assigned reviewer only when independent review was requested;
        otherwise run locally. Revisit affected text only for substantive
        new findings. Stop on convergence, cycles or no progress.
        Return findings without rewriting a read-only target`(text, reviewPass)
    return text
}
```
