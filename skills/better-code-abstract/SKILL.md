---
name: better-code-abstract
description: Use when reading, reviewing, designing, refactoring, or verifying APIs, specs, schemas, protocols, state machines, and code structure.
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
    // Follow callbacks: which locks, connections or worker slots stay occupied during each external wait?
    // Distinguish enriching a read from authorizing a write. Moving a guard outside a lock changes what can happen before the write.
    for (effect in model.`effects coordinated across components`()) {
        effect.`locate the promised transfer of authority and the destination check; interleave revocation, stale-owner-first writes, and successor settlement without writing`()
        effect.`trace what queued and active work still needs to settle; compare renewal, expiry, and trimming of every prerequisite`()
    }
    // Per deployment, trace producers to actual consumers, shared pools, producer/consumer config parity, and deadlines—including cleanup still running after drain returns.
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
        // Route every storage, cache, and pub/sub key through one scoping primitive (prefix, tenant, or ACL namespace) so no caller leaks raw keys.
        // Prefer replacing superseded concepts and delete zero-caller compatibility wrappers; make invalid/legacy states unrepresentable in types and schema.
        // Expose only config knobs justified by scope (do not mirror raw driver internals) and attach them to the owning layer directly (no fictional sub-sections).
        .`close S`()
        // T: reduce protocols to transport semantics (RPC, reverse RPC, subscription, stream offset) and explicit state-machine ops; prefer the underlying driver's native lifecycle primitives over custom reconnect loops.
        // Within one store, keep coupled mutations (multi-key writes, state + TTL/metadata) atomic in one server op on its clock with uniform units across sibling ops.
        // Across stores, show what prevents a stale effect at commit; isolate auxiliary failures and keep shutdown consistent with crash recovery.
        // Detach shared background, connection, and logger lifecycles from transient caller contexts; bind shutdown via structured cancellation hooks rather than per-call watcher goroutines.
        // Use bounded jittered backoff on contention retries; keep outer subscription/recovery loops running across non-terminal interruptions (exit only on caller cancel, resource close, or invalid input).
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
    //    When implementation collides with a repo naming or policy rule, check whether the rule itself is overbroad before distorting canonical terms or building exemption layers.
    //    Keep in-memory/fallback implementations aligned with live paths on eviction complexity, numeric width, and nil/zero-receiver guards.
    val change = model.`factor modular realization and translate directly into code`(CodeAbstractKeyword.entries)

    // 4. Convergence & verification before delivery.
    convergeAndVerify(change, scope, codebase)
    return change
}

/** Audit and verify a change before delivery so neither model debt nor weak tests survive to review. */
fun convergeAndVerify(change: CodeChange, scope: Scope, codebase: Codebase) {
    // 1. Change-surface & hygiene closure: treat net code or test bloat as a model smell.
    //    Remove policy/lint workarounds, distorted terminology, zero-caller compatibility tails,
    //    and stale pre-refactor wording or missing doc metadata across configs and generated schemas.
    change.`verify change-surface closure across contracts, schemas, docs, consumers, siblings, and code/test convergence`(scope)

    // 2. Real-artifact assertions & clean test harnesses:
    //    Assert real options, wire payloads, or server-side outcomes passed to dependencies—never tautological test helpers that merely restate internal branches.
    //    Test cross-store interleavings (pause check-to-write, let each side write first, and settle without writing), compare receipts against durable effects even on error, and exercise earliest expiry/trimming boundaries.
    //    Consolidate repeated fake servers into one shared harness with teardown guards and WaitGroup draining;
    //    use native virtual time (e.g. testing/synctest) for pure in-memory time tests while keeping real sockets and containers outside.
    change.`verify invariants against real artifacts with leak-free, non-tautological tests`(codebase)

    // 3. Least-privilege real-backend verification:
    //    Exercise server-side scripts, namespace scoping, and permission boundaries against an isolated real backend under least-privilege roles/ACLs
    //    (asserting both the minimal positive allowlist and negative cross-namespace denial), not only permissive mocks or superusers.
    change.`verify scripts and isolation boundaries on a least-privilege real backend`(scope)
}
```
