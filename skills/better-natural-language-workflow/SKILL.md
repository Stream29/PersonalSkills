---
name: better-natural-language-workflow
description: Use when creating, editing, or reviewing any natural language text, including human-facing replies, comments, explanations, docs, and AI-facing skills, rules, prompts, or task scripts.
---

# Better Natural Language Workflow

```kotlin
// While writing, refine for the intended reader.
// actual: SKILL.md
expect fun refineForHuman(text: NaturalLanguageText, reader: HumanReader): NaturalLanguageText
expect fun refineForAi(text: NaturalLanguageText, agent: TargetAgent): NaturalLanguageText

// Load only the selected passes for an assigned text review.
// actual: review.md
expect fun reviewLinearAttention(text: NaturalLanguageText, scope: Scope = text.fullScope)
expect fun ablateText(text: NaturalLanguageText, scope: Scope = text.fullScope)
expect fun reviewChanges(text: NaturalLanguageText, sources: Sources, confirmedIntent: Intent, scope: Scope = text.fullScope)
expect fun reviewWholeText(text: NaturalLanguageText, scope: Scope = text.fullScope)
expect fun convergeTextReview(
    text: NaturalLanguageText,
    reviewPass: (NaturalLanguageText) -> Unit,
): NaturalLanguageText

actual fun refineForHuman(text: NaturalLanguageText, reader: HumanReader): NaturalLanguageText {
    text.`Lead with the reader's question or decision. Omit what they already see or know.
        Prefer short bullets to long paragraphs. Reserve bold for essential words`(reader)
    return text
}

actual fun refineForAi(text: NaturalLanguageText, agent: TargetAgent): NaturalLanguageText {
    text.`Follow the agent's actual steps, tool habits and failure modes.
        Make the instructions usable without guessing or skipping steps`(agent)
    return text
}
```
