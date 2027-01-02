---
name: agent-script
description: Use to author, plan, and execute structured agent tasks and workflow scripts.
---

# AgentScript

## Import

```kotlin
// A task import names a specific instance; a skill or guide provides stateless definitions.
// Expand ~ on the executing host. Use relative paths for project skills, tasks and sibling
// guides; fix them on moves. Follow only imports the selected operation actually calls.
@file:Import("~/.agents/skills/ask-user/SKILL.md") // or a known guide directly
@file:Import("../executable/2026-11-05-build-bindings.md")
```

## Skill exports

```kotlin
// AgentScript notation, not a Kotlin build. Each public top-level skill function, object
// (including data object) or class has one bodyless expect and one actual. Declare in
// SKILL.md, its imported operations.md or the owning guide for guide-local entries.
// Each "// actual: file" routes the following declarations until the next group, relative
// to the declaring file (name it for same-file bodies). Discovery neither loads nor runs them.
// Match the full signature incl. receiver, suspend, type parameters, vararg and result.
// Only expect supplies defaults. Read the selected body, guards, dependencies and cleanup.
// Stop on missing inputs, ambiguous/missing implementations or mismatch.
// Helpers: private within a file, internal across siblings. Examples, members, task scripts
// and prose references aren't exports. Example pair, not part of this skill:
//   // actual: sync.md
//   expect fun Device.sync(force: Boolean = false)
//   actual fun Device.sync(force: Boolean) = withContext(this) { `Sync`(force) }
```

## Subtask

```kotlin
// A standalone document defines one parameterized function and owns its state and output.
val bindings = BuildBindings(revision) // blocks until the subtask returns its deliverable
```

## Skill

```kotlin
// Either import and call from a subtask with pinned arguments and scope in a trailing comment,
// or inline the actual steps and guards with expect defaults. The copy isn't another export.
```

## Subagent Delegation

```kotlin
// Delegate scope, deliverable and checks. Keep consecutive work together unless expertise,
// independence or parallelism warrants a handoff. Join this scope's children and use results.
coroutineScope {
    launch { BuildApp(bindings) }
    BuildAgent(bindings)
}
`Integrate both artifacts`()
```

## Suspend Function

```kotlin
// User questions and uncertain-duration operations suspend. Park /*PC*/ on the call,
// retaining ownership but not a card lock or idle slot. Bind decisions and grants as values.
val answer = askUser(questions)
```

## Resource Scope

```kotlin
// Release on every exit after actual use (including background work). Lock cards only
// for short read-check-write sections, never across work or waits.
`Acquire worktree`().use { tree -> `Apply settled change`(tree) }
```

## Error Handling

```kotlin
// try/catch specifies failure semantics, not cleanup. On surprise stop, report effects
// and remaining work, then replan from the user's decision. Back up before live config
// changes; on confirmed failure restore only affected state and rethrow.
```

## Control Flow

```kotlin
// Express branches and loops directly; bound iterations. Refresh external facts immediately
// before irreversible/public effects and throw on drift.
if (answer.choice == "Approve") {
    if (`Refresh head, discussion, CI and rules`().differsFrom(reviewed)) throw ReviewOutdated()
    val receipt = `Submit APPROVE on reviewed head`(reviewed)
}
```

## Progress

```kotlin
// One /*PC*/ immediately before each active coroutine's current or suspended call.
// Earlier steps: receipt and coverage limits. Later steps: pending; rewrite these to replan.
// While blocked on a subtask, summarize its own position on the parent's call.
/*PC*/BuildBindings(revision) // waiting for the existing build
// Use conclusive success; report definite no-effect failure. On partial effects, conflict,
// disconnect or uncertainty, reconcile the original call and resume only missing work.
// Acceptance isn't completion. Clear the last marker only after script, required children,
// deliverables and agreed acceptance finish with no unresolved effects.
```

## Task Scope

```kotlin
// On tasks and subtasks put # Task Scope before # Task Script. Describe work, not authority
// or history. Use only relevant dimensions and useful size estimates: Context (sources,
// entries, conditional reads), Effects (targets, operations, writes/files), Resources
// (sharing, timing), Outcome (observable delivery; acceptance only as agreed).
```

## Task State

```kotlin
// Beside # Task Script, keep sourced decisions, reasons and grants (including verification)
// in # Task State. Bind results by variable. Resume from owner, outstanding calls, receipts,
// versioned evidence and /*PC*/, not a second queue. Update scope when it changes.
```

## Execution Context

```kotlin
// Change machine, privileges or workspace with withContext, not function parameters.
// Combine elements with +; enclosed steps and subtasks inherit them.
withContext(device + Sudo) { `Apply authorized change`() }
```
