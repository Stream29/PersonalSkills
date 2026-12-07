---
name: better-frontend-design
description: Use when designing, porting, or refining frontend, Wasm, desktop UI, or visual diagrams.
---

# Better Frontend Design

```kotlin
enum class FrontendDesignKeyword {
    // Interaction & Visual Alignment
    ReferenceParity, DomainSemanticAdaptation, TypographyHierarchy, CompactSpacing,
    TreeIndentationPadding, SoftWrapNoScrollbarOverlap, SpecializedItemRendering,
    CollapsibleHistory, MarkdownPipeline, BottomBarAndContextMenus,
    LightDarkTheme, MultiScaleViewport,

    // State & Data Flow Management
    SingleSourceOfTruth, UnidirectionalDataFlow, DomainVsTransientUiState,
    NewVsActiveSessionBoundary, NonBlockingPagination, StreamingResponsiveness,

    // Verification & Comparison
    DiagramSubgraphDirection, MultiStateSideBySideCheck,
}

fun deliverFrontendDesign(change: UiChange, reference: ReferenceUi? = null): VerifiedUi {
    // Hard rule: never use U+00B7 (MIDDLE DOT) as a separator in any authored UI or design
    // artifact, including mockups, diagrams, status bars, summaries, tooltips, and fallback states.
    // No exceptions for existing components or references; do not swap in a lookalike separator
    // or strip the character from user content and verbatim data.

    // Compare the existing action set, order, availability, confirmation, and focus across
    // equivalent entry points. Adapt controls to the host, not the operation's semantics.
    change.`inspect and reuse the closest in-product component and interaction contract`()

    val peer = if (change.`introduces or changes a presentation pattern`()) {
        // Prefer a mature peer solving the same user task in the same component and state.
        // Inspect the running UI, an official screenshot/demo, or upstream rendering code.
        // A product name, a generic style guide, or an unrelated screen is not a reference.
        `Inspect a mature peer's equivalent UI before proposing or implementing the pattern`(change, reference)
            ?: error("Report what you checked; do not proceed with the pattern without a verified reference.")
    } else null
    val examples = listOfNotNull(reference, peer).distinct()
    for (example in examples) {
        change.`record the exact screen, state, and evidence; separate 1-to-1 parity from domain adaptation`(example)
    }

    if (change.`changes navigation, layout, or live content`()) {
        change.`preserve unaffected selection, focus, reading position, and layout preferences`()
    }
    if (change.`changes asynchronous states`()) {
        // Acknowledge actions promptly. Do not duplicate a healthy state the UI already conveys.
        // Ignore replies from superseded requests after switching, closing, or reopening.
        change.`distinguish pending, loaded-empty, and failed states; offer a valid next action on failure`()
    }
    if (change.`changes a grouped list or tree`()) {
        // Derive parentage and action scope from stable IDs, not labels or indentation.
        // Keep the control that reveals hidden children reachable after filtering.
        change.`check sibling groups and repeated child labels through collapse, filter, and reload`()
    }

    // Use the observed hierarchy: gap or line break for independent fields, natural wording
    // or parentheses for qualifiers, columns or a labeled badge for metadata where appropriate.
    // Preserve approved copy and behavior wherever compatible with the separator rule.
    // Do not drop meaning or just substitute another punctuation mark.
    change.`check and apply relevant concerns`(FrontendDesignKeyword.entries)
    // Check shared formatters, localized strings, and generated content for literal, escaped,
    // or encoded forms. For code changes, assert the intended grouping or text in a regression test.
    change.`fix authored middle-dot separators in changed design artifacts and UI sources`()
    // Exercise affected clients, themes, narrow widths, boundary inputs, and fallback states.
    if (change.`changes an interaction or its hit targets`()) {
        // Screenshots, mockups, and offscreen callbacks do not prove host input works.
        change.`exercise trigger, completion, and cancellation or failure with real input at the product entry point`()
    }
    // Report unrendered states and untested inputs as unverified.
    return change.`verify the separator rule and reference comparison in the live browser or renderer`(examples)
}
```
