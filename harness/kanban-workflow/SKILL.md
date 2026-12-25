---
name: kanban-workflow
description: Track multi-step work and sync cards with Git. Pipeline roles (Producer, Discussion Planner, Executable Worker, Supervisor). Find code to cut via reuse or simpler models (issue-scan).
---

# Kanban Workflow

```kotlin
@file:Import("~/.agents/skills/agent-script/SKILL.md")
@file:Import("operations.md") // Public signatures and guide paths, on demand.

enum class Phase(val dir: String) {
    Discussion("kanban/discussion/"),
    Planning("kanban/planning/"),
    Executable("kanban/executable/"),
    Active("kanban/active/"),
    Done("kanban/done/"),
}

/**
 * Markdown document named `YYYY-MM-DD-title.md` (stable unique filename across phases).
 * Tasks form a tree via [parent] and [subtasks]: decomposed work, subagent delegations,
 * and shared resource locks are standalone child [Task] documents imported by [script].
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
