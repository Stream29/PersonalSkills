---
name: better-code-abstract
description: Use when reading, reviewing, designing, or refactoring APIs, specs, schemas, protocols, state machines, and code structure.
---

# Better Code Abstract

```kotlin
enum class CodeAbstractKeyword {
    // Strategic & Boundaries
    Domain, BoundedContext, SingleResponsibility, SpecVsImplBoundary,
    Partnership, SharedKernel, CustomerSupplier, Conformist,
    AntiCorruptionLayer, OpenHostService, PublishedLanguage, SeparateWays,

    // Tactical & State/Schema
    Entity, ValueObject, Aggregate, AggregateRoot, DomainService, DomainEvent,
    Module, Repository, ApplicationService, DtoDoPo,
    SingleSourceOfTruth, FineGrainedQueryableSchema,

    // Contracts & Simplicity
    MinimalOrthogonalPrimitives, ExtensionComposition, StatelessObjectOverBuilder,
    ExplicitIntentNoArbitraryDefaults, ChannelVsRpcSymmetry,
    ZeroPassThroughIndirection, StructuredResourceLifecycle,
}

/** When reading, auditing, or reviewing existing code or PRs, recover its mathematical model first. */
fun understandCodeModel(code: Codebase): MathematicalModel {
    // Do not read code purely as line-by-line business prose.
    val model = code.`abstract into sets, entity ownership, cardinality, state machine, invariants, and dataflow or pub-sub topology`()
    // Surface model violations (legacy leaks, misplaced state, ID/name leakage, hidden I/O in assemblers,
    // defensive splits, non-transparent PR structural shifts) and check sibling domains for the same pattern.
    model.`diagnose model leaks, structural shifts, complexity sources, and sibling-domain parity`(code)
    return model
}

/** Before writing or refactoring code, close the mathematical model first, then translate it into code. */
fun designAndImplement(intent: Requirement, codebase: Codebase): CodeChange {
    // Check existing in-repo modules, sibling domains, and mature peers before inventing a mechanism.
    // Reuse core invariants without blindly copying unneeded branches.
    val existing = understandCodeModel(codebase)

    val model = `Establish a complete mathematical model before writing code`(intent, existing)
        .`check relevant concepts without mechanical over-application`(CodeAbstractKeyword.entries)
        // Persist stable internal IDs only (including history/audit records); parse external names at ingress and project from IDs at display/context boundaries.
        // Attach state to its lifecycle owner with explicit cardinality; separate client-local, shared domain, and recomputable derived state.
        .`fix entity ownership, cardinality, identity-vs-projection, and state placement`()
        // Reduce protocols to transport semantics (RPC, subscription, reverse RPC, streaming offset) and explicit state-machine ops.
        // For any mutation that branches on live state, trace lost-receipt retries and mid-flight crashes:
        // deduplicate caller-generated idempotency keys before branching, separate provably-not-sent from unknown-outcome (no speculative replay).
        // Keep multi-key mutations atomic on a single server clock; isolate auxiliary failures and keep shutdown consistent with crash recovery.
        .`close transport, state-machine, idempotency, atomicity, and failure invariants`()
        // Prefer replacing superseded concepts over parallel legacy; make invalid/legacy states unrepresentable via types and schema constraints.
        // Do not add redundant materialized columns, new persisted record types, or history backfills/reconstructions
        // when existing indexed queries or narrow read-boundary projections already close the model cleanly.
        .`close the model without legacy coexistence or unnecessary schema churn`()
        .`keep each file/module within its single responsibility and public contracts in the spec boundary`()
        .`expose minimal orthogonal primitives on contracts and compose business views via extensions`()
        // Never build collection reads by mapping single-item I/O loaders; pure assemblers must perform zero I/O.
        .`align collection reads with batch storage queries matching real access paths`()
        // Lock real system premises first; delete defensive permission tables, arbitrary restrictions, artificial terminal states,
        // unrequested features, pass-through wrappers, unmotivated builders, and arbitrary default arguments.
        .`ablate defensive complexity, speculative states, and bloat; verify change-surface closure`()

    return model.`translate closed mathematical model directly into code`()
}
```
