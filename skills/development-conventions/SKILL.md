---
name: development-conventions
description: Read, design, review, refactor or verify code structure, APIs, specs, schemas, protocols and state machines. Frontend/Wasm/desktop UI, diagrams and Mermaid.
---

# Development Conventions

```kotlin
// actual: SKILL.md
expect fun loadDesignGuides(work: Work)

actual fun loadDesignGuides(work: Work) =
    `Read matching guides together and apply the operations selected by the assignment`(work)

// actual: better-code-abstract.md
// Read, model, review or refactor code structure and contracts; run convergeAndVerify only for delegated verification tasks.
expect fun understandCodeModel(code: Codebase): MathematicalModel
expect fun designAndImplement(intent: Requirement, codebase: Codebase): CodeChange
expect fun convergeAndVerify(change: CodeChange, scope: Scope, codebase: Codebase)

// actual: better-frontend-design.md
// Design, port or refine UI or visual layouts. Skip for Mermaid source alone.
expect fun deliverFrontendDesign(change: UiChange, reference: ReferenceUi? = null): UiDelivery

// actual: better-mermaid-workflow.md
// Author, refine or verify Mermaid.
expect fun constructMermaidDiagram(intent: DiagramIntent, sources: Sources): MermaidDiagram
expect fun verifyRenderedDiagram(diagram: MermaidDiagram, maxWidthPx: Int = 740): MermaidDiagram
```
