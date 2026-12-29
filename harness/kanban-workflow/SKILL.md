---
name: kanban-workflow
description: Track multi-step work and sync cards with Git. Pipeline roles (Producer, Discussion Planner, Executable Worker, Supervisor). Review a requested target or scan for simpler models and reuse (issue-scan).
---

# Kanban Workflow

```kotlin
@file:Import("~/.agents/skills/agent-script/SKILL.md")
@file:Import("operations.md") // Public signatures and guide paths, on demand.

enum class Phase(val dir: String) {
    Discussion("kanban/discussion/"),
    Planning("kanban/planning/"),
    Executable("kanban/executable/"), // Settled revision: no decisions remain for its agreed work; runtime dependencies may still wait.
    Active("kanban/active/"),
    Done("kanban/done/"),
}

/**
 * Markdown document named `YYYY-MM-DD-title.md` (stable unique filename across phases).
 * [scope] defines the outcome and constraints, [script] the operations, [state] the facts.
 * An imported subtask serves its parent's outcome. Neither a resource nor a dispatch is a goal.
 */
data class Task(
    val fileName: String, // YYYY-MM-DD-title.md
    var phase: Phase,
    val scope: TaskScope,   // # Task Scope (see agent-script)
    val script: TaskScript, // # Task Script (fenced kotlin block written in AgentScript)
    val state: TaskState,   // # Task State (decisions, grants, evidence and resume state)
    val parent: Task? = null,
    val subtasks: List<Task> = emptyList(),
    val dependencies: List<Task> = emptyList(),
)
```
