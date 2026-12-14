---
name: better-frontend-design
description: Use when designing, porting, or refining frontend, Wasm, desktop UI, or visual diagrams.
---

# Better Frontend Design

```kotlin
enum class FrontendDesignKeyword {
    // A: Grounding & Parity Contract
    ReferenceParity, DomainSemanticAdaptation, BottomBarAndContextMenus,

    // T: Interaction & State Dynamics
    SingleSourceOfTruth, UnidirectionalDataFlow, DomainVsTransientUiState,
    NewVsActiveSessionBoundary, NonBlockingPagination, StreamingResponsiveness,

    // V: Direct Visual Projection
    DirectDomainProjection, TypographyHierarchy, CompactSpacing,
    TreeIndentationPadding, SoftWrapNoScrollbarOverlap, SpecializedItemRendering,
    CollapsibleHistory, MarkdownPipeline, SingleLineEllipsizedPreview,
    EasyCopyKeyValues, LightDarkTheme, MultiScaleViewport, DiagramSubgraphDirection,

    // Verification
    MultiStateSideBySideCheck,
}

fun deliverFrontendDesign(change: UiChange, reference: ReferenceUi? = null): UiDelivery {
    // Hard rule (all authored UI/design artifacts: mockups, diagrams, status bars, summaries, tooltips, fallbacks;
    // no exemptions for existing components or references): never use U+00B7 (MIDDLE DOT) as a separator,
    // swap in lookalikes/other punctuation, or alter user content and verbatim data.

    // 1. Grounding & parity contract (A):
    //    When applicable, reuse closest in-product contract: preserve action set, order, availability, confirmation,
    //    and focus across equivalent entries; adapt controls to the host, not operation semantics.
    val peers = change.newOrChangedPresentationPatterns.mapNotNull { pattern ->
        // Prefer a mature peer solving the same task, component, and state (running UI, official screenshot/demo, or upstream code;
        // product names, generic style guides, and unrelated screens fail).
        `inspect mature peer before proposing or implementing`(pattern, reference) ?: run {
            change.`report checked sources and hold back unverified pattern and dependents`(pattern)
            null
        }
    }
    if (change.unblockedWork.isEmpty()) return change.`stop blocked on peer evidence`()
    // Record exact screen, state, and evidence: for `reference`, audit features, controls, and layout item-by-item without silent drops;
    // for `peers`, scope strictly to each borrowed pattern.
    val contract = change.`establish parity and interaction contract`(reference, peers)

    // 2. Interaction & state dynamics (T):
    val states = change.`derive interaction states`(contract, FrontendDesignKeyword.entries)
    if (change.`changes navigation, layout, or live content`())
        states.`preserve unaffected selection, focus, reading position, and layout preferences`()
    if (change.`changes asynchronous states`()) {
        // Acknowledge promptly; ignore superseded replies after switching, closing, or reopening.
        states.`distinguish pending, loaded-empty, and failed states; offer a valid next action on failure`()
    }
    if (change.`changes a grouped list or tree`()) {
        // Parentage and action scope follow stable IDs (never labels/indentation); keep reveal controls reachable after filtering
        // and identically labeled siblings distinguishable where users must choose.
        states.`enforce tree identity and revealability invariants`()
    }

    // 3. Direct visual projection (V) & sign-off:
    //    Keep UI self-evident with minimal prose and body-size copy; omit redundant healthy states the UI already conveys; never wrap content in cards.
    //    Replace cards and U+00B7 with observed hierarchy: gap/break for independent fields, wording/parentheses for qualifiers,
    //    columns/labeled badge for metadata (preserve meaning and compatible approved copy/behavior).
    val view = change.`project domain model, states, and parity into layout`(contract, states, FrontendDesignKeyword.entries)
    val finalDesign = if (change.`needs layout or interaction sign-off`()) {
        change.`preview interactive prototype in live browser flow and fold feedback`(contract, states, view)
            ?: return change.`stop at draft`(view)
    } else Triple(contract, states, view)

    // 4. Apply & inverse live verification (obey execution authorization; report unexecuted/unrendered items as unverified):
    change.`apply design`(finalDesign)
    // Sweep changed artifacts, UI sources, shared formatters, localized strings, and generated content (literal, escaped, encoded).
    change.`fix authored middle-dot separators`()
    if (change.`changes grouping, separators, or displayed text in code`())
        `assert intended grouping or text in a regression test when authorized`(change)
    if (change.`changes a grouped list or tree`())
        change.`check sibling groups and repeated child labels through collapse, filter, and reload`()
    if (change.`changes interaction or hit targets`()) {
        // Screenshots, mockups, and offscreen callbacks do not prove host input.
        change.`exercise trigger, completion, and cancellation or failure with real product-entry input`()
    }
    // Exercise affected clients, themes, viewport scales, narrow widths, boundary inputs, and fallback states.
    return change.`verify grouping, separator rule, and contract parity in live browser or renderer`(finalDesign)
}
```
