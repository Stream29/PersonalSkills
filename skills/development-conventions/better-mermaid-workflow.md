# Better Mermaid Workflow

```kotlin
/** Construct a Mermaid diagram from verified sources via graph-basis, rank, and syntax reductions. */
actual fun constructMermaidDiagram(intent: DiagramIntent, sources: Sources): MermaidDiagram {
    // As in other authored diagrams, never use U+00B7 as a separator. Preserve verbatim user content.
    // 1. Semantic basis G = (V, E):
    //    - Fix one viewpoint answering intent (black-box boundary, module split, or runtime topology).
    //    - Partition V by state/connection invariants: merge identical roles; keep distinct behaviors separate.
    //    - Admit edges e in E strictly from direct links in sources; coalesce reciprocal pairs into `<-->` or `<-.->`.
    //    - Carry only canonical names on nodes and short action verbs on edges; place attributes, parentheses, and rationale in prose.
    val basis = `Derive quotient graph G = (V, E) from viewpoint and verified links`(intent, sources)

    // 2. Constructive rank & embedding reduction:
    //    - Orient main causality north-south (`flowchart TD`; use `LR` only for width-1 chains, or sequence/state when sequential).
    //    - Dagre breaks cycles by DFS visit order and directs `<-->`/`<-.->` left-to-right: write forward/reciprocal edges strictly `upper --> lower` or `upper <--> lower`, keep write-only/bridge peers above shared hubs when `Turn -.-> Peer` feedback exists, and emit feedback edges last.
    //    - Bound rank width (|R_i| <= 3): wrap adjacent 2..3-node ranks in `subgraph` tiers (omit wrappers on 1-node ranks and middle ranks bypassed by skip spans), split >3 fan-out via `upperNode ~~~ lowerNode`, align peers to lower-tier neighbors, and tune `nodeSpacing`/`rankSpacing`/`padding`/`diagramPadding`/`curve`.
    //    - Subgraph direction: omit `direction` inside `subgraph` when nodes link outside and inherit outer `flowchart TD`; only add `direction TB`/`BT`/`LR`/`RL` when subgraph-level edges or an explicit orientation override need it (never `direction TD` — Mermaid's subgraph lexer rejects `TD`).
    val embedded = `Reduce G to layered north-south layout with bounded tiers and spacing`(basis)

    // 3. Portable syntax projection:
    //    - Emit standard Mermaid syntax (`-->`, `<-->`, `-.->`, `<-.->`) with quoted labels whenever punctuation appears.
    //    - Wrap wide edge labels with `<br/>` and adjust `themeVariables.fontSize` (e.g., `'14px'`) when dense label bands stretch beyond column width.
    val diagram = `Serialize embedded graph in portable Mermaid syntax`(embedded)

    return when {
        // Run visual convergence only when layout verification/refinement is requested.
        intent.requiresVisualVerification -> verifyRenderedDiagram(diagram)
        // Direct source: 0 render calls by default; parse once only when syntax checking is requested or a parse error was reported.
        `Syntax checking was requested or a parse error was reported`(intent) ->
            `Parse once with the available local Mermaid engine`(diagram)
        else -> diagram
    }
}

/** Converge layout by rendering inside a narrow viewport and inspecting the image visually. */
actual fun verifyRenderedDiagram(diagram: MermaidDiagram, maxWidthPx: Int): MermaidDiagram {
    var current = diagram
    val workspace = `Prepare clean temporary scratch directory`()
    try {
        // Bound iterations to the assigned layout scope.
        // Stop on convergence, no progress or a repeated layout.
        do {
            // Batch tool/bundle lookup, HTML render, viewBox/overlap metrics, and PNG capture into one command per iteration.
            // Pass raw Mermaid source via JS `mermaid.render` or `<script type="text/plain">` so browser DOM keeps `<br/>` intact.
            val image = `Render current Mermaid in headless browser or local CLI within container width`(current, maxWidthPx, workspace)
            val inspection = `Open rendered PNG visually and measure viewBox, scale ratio, wrapping, and box disjointness`(image)
            // Fixed point: maxWidthPx / viewBox.width >= 0.75 (ideally viewBox.width <= maxWidthPx), disjoint label/node boxes, balanced wraps.
            if (!inspection.converged) {
                current = `Adjust tier anchors, spacing, node ordering, fontSize/padding, or concise/wrapped labels`(current, inspection)
            }
        } while (!inspection.converged && `Progress made, layout not repeated, and within assigned scope`(current, inspection))
    } finally {
        `Remove temporary HTML, SVG, and PNG render files`(workspace)
    }
    return current
}
```
