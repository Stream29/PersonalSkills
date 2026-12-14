---
name: better-code-abstract
description: Use when reading, reviewing, designing, or refactoring APIs, specs, schemas, protocols, state machines, and code structure.
---

# Better Code Abstract

```kotlin
enum class CodeAbstractKeyword {
    // S: State & Identity
    SingleSourceOfTruth, Entity, ValueObject, Aggregate, AggregateRoot, DomainEvent,

    // T: Transitions & Lifecycles
    ChannelVsRpcSymmetry, StructuredResourceLifecycle, DomainService, ApplicationService,

    // P: Observations & Queries
    FineGrainedQueryableSchema, Repository,

    // Realization: Boundaries, Contracts & Simplicity
    Domain, BoundedContext, SingleResponsibility, SpecVsImplBoundary, Module, DtoDoPo,
    Partnership, SharedKernel, CustomerSupplier, Conformist,
    AntiCorruptionLayer, OpenHostService, PublishedLanguage, SeparateWays,
    MinimalOrthogonalPrimitives, ExtensionComposition, StatelessObjectOverBuilder,
    ExplicitIntentNoArbitraryDefaults, ZeroPassThroughIndirection,
}

/** When reading, auditing, or reviewing existing code or PRs, recover its mathematical model first. */
fun understandCodeModel(code: Codebase): MathematicalModel {
    // Do not read code purely as line-by-line business prose.
    val model = code.`recover (S, T, P): sets, owners, cardinality, state machine, invariants, dataflow/pub-sub, and boundaries`()
    // Surface legacy leaks, misplaced state, ID/name leakage, hidden assembler I/O, defensive splits, and non-transparent PR shifts.
    model.`diagnose model leaks, structural shifts, complexity sources, and sibling-domain parity`(code)
    return model
}

/** Before writing or refactoring code, lock premises, close (S, T, P) and realization, then translate. */
fun designAndImplement(intent: Requirement, codebase: Codebase): CodeChange {
    // 1. Premises & reuse: check in-repo modules, sibling domains, and mature peers first; reuse invariants, not surplus branches.
    val existing = understandCodeModel(codebase)
    val scope = `lock real premises, actual scenario count, and supported continuations`(intent, existing)

    // 2. Quotient behavioral model (S, T, P): apply relevant CodeAbstractKeyword concepts without mechanical over-application.
    //    Merge behavioral states only if enabled actions, observations, and promised effects agree now and across supported continuations (incl. recovery).
    //    Drop anything unsupported by `scope`: unsolicited defenses (permission tables, fake boundary policing, personal-project ID redaction),
    //    arbitrary restrictions, artificial terminal states, and unrequested features.
    val model = `close minimal behavioral model`(scope, existing, CodeAbstractKeyword.entries)
        // S: fix lifecycle owner and cardinality; separate client-local, shared domain, and recomputable state.
        // Persist stable internal IDs only (incl. history/audit); parse names at ingress and project at display/context boundaries.
        // Prefer replacing superseded concepts; make invalid/legacy states unrepresentable in types and schema.
        .`close S`()
        // T: reduce protocols to transport semantics (RPC, reverse RPC, subscription, stream offset) and explicit state-machine ops.
        // Keep multi-key mutations atomic on one server clock; isolate auxiliary failures and keep shutdown consistent with crash recovery.
        .`close T`()
        // P: derive reads from S along real access paths; if existing indexed queries or narrow read-boundary projections suffice,
        // add no redundant materialized columns, persisted record types, or history backfills/rebuilds.
        .`close P`()
    for (op in model.mutationsBranchingOnLiveState) {
        // Lost-receipt retries & mid-flight crashes: deduplicate caller-generated idempotency keys before branching;
        // separate provably-not-sent from unknown-outcome (no speculative replay).
        op.`close retry and crash invariants`()
    }

    // 3. Realization: public contracts in spec (not impl); batch collection queries along real access paths
    //    (never map single-item I/O loaders; pure assemblers do zero I/O); apply Realization keywords.
    val change = model.`factor modular realization and translate directly into code`(CodeAbstractKeyword.entries)

    // 4. Convergence: model convergence must drive code and test convergence—treat net code or test bloat as a model smell,
    //    and unit-test core model invariants rather than redundant implementation trivia.
    change.`verify change-surface closure across contracts, consumers, siblings, and code/test convergence`(scope)
    return change
}
```
