# Text Review

```kotlin
actual fun reviewLinearAttention(text: NaturalLanguageText, scope: Scope) {
    text.`Read prose, lists, labels and cells as a newcomer. Split only clauses that force
        backtracking; preserve voice and natural Chinese order. Replace opaque shorthand
        with plain words, keeping identifiers and clear colloquialisms. Remove decorative
        bold. For unexplained rules add a brief sourced reason, not in summaries,
        descriptions or deliberately terse notes`(scope)
}

actual fun ablateText(text: NaturalLanguageText, scope: Scope) {
    for (passage in text.passagesIn(scope)) {
        val shorter = `Try deleting or shortening without adding empty prohibitions`(passage)
        if (shorter.`keeps meaning, reasons, voice, constraints, clarity and markers such as FIXME`())
            passage.replaceWith(shorter)
    }
}

actual fun reviewChanges(text: NaturalLanguageText, sources: Sources, confirmedIntent: Intent, scope: Scope) {
    text.`Check additions, deletions and rewrites against sources and intent. Investigate
        uncertain facts; ask about unclear intent. Preserve meaning and distinguish facts,
        assumptions, proposals and decisions`(scope, sources, confirmedIntent)
}

actual fun reviewWholeText(text: NaturalLanguageText, scope: Scope) {
    text.`Check section roles, order, terminology and consistency throughout.
        Only within scope merge duplicates, move misplaced content and remove obsolete claims`(scope)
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
