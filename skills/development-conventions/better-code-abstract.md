# Better Code Abstract

```kotlin
enum class CodeAbstractKeyword {
    // State, transitions, projections
    SingleSourceOfTruth, Entity, ValueObject, Aggregate, AggregateRoot, DomainEvent,
    ChannelVsRpcSymmetry, StructuredResourceLifecycle, DomainService, ApplicationService,
    FineGrainedQueryableSchema, Repository,
    // Realization
    Domain, BoundedContext, SingleResponsibility, SpecVsImplBoundary, Module, DtoDoPo,
    Partnership, SharedKernel, CustomerSupplier, Conformist,
    AntiCorruptionLayer, OpenHostService, PublishedLanguage, SeparateWays,
    MinimalOrthogonalPrimitives, ExtensionComposition, StatelessObjectOverBuilder,
    ExplicitIntentNoArbitraryDefaults, ZeroPassThroughIndirection,
}

actual fun understandCodeModel(code: Codebase): MathematicalModel {
    val model = code.`Recover state (S), transitions (T) and projections (P):
        sets, owners, cardinality, state machine, invariants, dataflow, subscriptions and boundaries`()
    for (effect in model.`cross-component effects`()) {
        // Enriching reads doesn't authorize writes. Moving a check outside a lock opens a race.
        effect.`Locate authority transfer and destination check. Interleave revocation, stale
            owner writing first and successor settlement without a write. Trace what queued
            and active work needs through renewal, expiry and trimming`()
    }
    model.`Per deployment follow producers to actual consumers. Check configuration parity,
        shared pools, locks, connections and slots held across callback waits, deadlines and
        cleanup after drain. Flag misplaced or legacy state, leaked names/IDs, hidden assembler
        I/O, defensive splits, unexplained PR changes and complexity in scope`(code)
    return model
}

actual fun designAndImplement(intent: Requirement, codebase: Codebase): CodeChange {
    val existing = understandCodeModel(codebase)
    val scope = `Pin premises, real scenario count and supported continuations.
        Check repo, siblings and mature peers for reusable invariants, not surplus branches`(intent, existing)
    // Merge states only if enabled actions, observations and promised effects agree now and
    // on every supported continuation including recovery. Exclude unsolicited features, limits,
    // defensive permission tables, artificial endpoints and unrequested personal-project redaction.
    val model = `Derive the minimal behavior; use only relevant concepts`(scope, existing, CodeAbstractKeyword.entries)

    model.`S: fix lifecycle owner and cardinality. Separate local, shared and derived state.
        Persist only stable internal IDs even in history/audit. Resolve names at ingress,
        project for display/context. Scope storage, cache and pub/sub keys through one primitive.
        Expose only justified config at its owner, not driver mirrors or invented sections.
        Exclude invalid and retired states by type and schema`()
    // Controlled/single cluster: default to one stop-the-world hard cut with paired in-place
    // forward/reverse migrations, not a full backup, clone or fake rollback. Restore previous
    // replicas on pre-mutation abort. Retire old shapes; unless requested, no unfinished
    // default-off write flags, open recovery/cleanup or rejection stubs for old binaries.

    model.`T: separate transport (RPC, reverse RPC, subscriptions, offsets) from state operations.
        Prefer native driver lifecycles. Couple keys, state and TTL/metadata in one atomic server
        operation on its clock with consistent units. Across stores fence stale commits, isolate
        auxiliary failures and align shutdown with crash recovery. Own shared jobs, connections
        and loggers outside transient calls; use structured cancellation, not per-call watchers.
        Bound contention retries with jitter. Keep subscription/recovery loops alive until
        caller cancellation, resource closure or invalid input`()
    for (op in model.mutationsBranchingOnLiveState)
        op.`Deduplicate caller idempotency keys before branching. Distinguish proven non-send
            from unknown effects after a crash or lost receipt; never replay on speculation`()

    model.`P: derive reads from S along actual access paths. Prefer indexed queries or narrow
        read projections to extra columns, persisted records, backfills or history rebuilds`()
    val change = model.`Translate directly to modules. Public contracts belong in spec, not impl.
        Batch collection queries; no per-item loads or I/O in assemblers. Challenge overbroad
        policies before distorting names or adding exemptions. Match in-memory and fallback
        behavior on eviction cost, numeric width and nil/zero receivers`(CodeAbstractKeyword.entries)
    change.`Remove superseded representations and unused compatibility wrappers; migrate consumers`(scope)
    return change
}

actual fun convergeAndVerify(change: CodeChange, scope: Scope, codebase: Codebase) {
    // Let defects fail loudly in tests. Both layers are routine unless explicitly exempted.
    if (`Code change not explicitly exempted`(scope)) {
        change.`Apply and run affected lightweight unit tests: minimal falsifiable S/T/P witnesses,
            not business cases or presentation snapshots. Check real options, wire payloads or
            server outcomes; don't reimplement branches in helpers, fake stores or mock backends.
            Pause between check and write; let each store write first or settle without writing.
            Compare receipts to durable effects even on error. Exercise earliest expiry/trimming`(codebase)
        // Share a guarded test-server harness and drain WaitGroups. Use native virtual time for
        // in-memory tests only; keep sockets and containers outside.
    }
    if (`Code change not explicitly exempted or heavy verification authorized`(scope)) {
        change.`Run lightweight black-box E2E/startup smoke on real artifacts at public boundaries.
            Cover affected wiring, startup, migration and platform behavior with least privilege
            and minimal protocol stubs for uncontrollable services. Assert user invariants, not
            internal types, copy or counts. Lighten costly E2E rather than dropping it`(scope)
    }
    // Heavy or high-impact isolation, devices, live services and production follow AGENTS.md.
    if (`Explicitly approved and planned extra verification`(scope))
        change.`Run only those checks`(scope)
}
```
