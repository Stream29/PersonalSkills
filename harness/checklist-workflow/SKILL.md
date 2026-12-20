---
name: checklist-workflow
description: Use when consulting or maintaining SOPs, key designs, or task-local checks.
---

# Checklist Workflow

```kotlin
// Location: the repository's dedicated checklist directory, one descriptive filename per topic;
// otherwise the repository's existing context-management structure and formats.
// Confirm a suitable location with the user if none exists.

fun updateProjectSOP(change: String) {
    `Update the project-wide procedure when the agreed process changes`(change)
}

fun recordDesignDecision(decision: String) {
    // Only confirmed decisions are valuable; organize them by domain.
    `Check the decision against existing designs and resolve conflicts with the user`(decision)
    `Record the confirmed decision in its domain checklist`(decision)
}

fun addTaskChecks(task: Task, checks: List<String>) {
    // Keep checks inline in the task or subtask document or board entry, not in separate checklist files.
    `Write the checks inline in the task`(task, checks)
}
```
