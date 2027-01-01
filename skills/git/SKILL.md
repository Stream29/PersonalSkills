---
name: git
description: Use for Git reads, including during investigation, and when considering, creating or pushing commits. From the first PTY batch, use git --no-pager or batch-local GIT_PAGER=cat for reads that may page.
---

# Git

```kotlin
@file:Import("~/.agents/skills/kanban-workflow/delivery.md")

// actual: SKILL.md
expect fun readGit()
expect fun commitChanges()
expect fun pushChanges()

actual fun readGit() {
    // For log, diff, show, grep, etc., disable paging locally in a PTY. Never change global config or pipe to cat to suppress paging.
    `Run the original query preserving refs, paths, filters, limits, output and exit status`()
    // A running terminal or a replayed prompt alone doesn't identify a live pager.
    if (`This read is waiting for pager input`()) {
        `Release only its pager or owned terminal and resume only unfinished reads with paging disabled`()
    }
    `Reuse completed reads even if a later command fails; report that command's failure`()
}

actual fun commitChanges() {
    if (!`User explicitly requested a commit`()) return
    // Unverified end to end: default pre-commit code review gate.
    if (`Commit includes non-doc/board code changes and wasn't explicitly exempted`()) {
        `Run one fresh-context read-only Astra review on the final diff; resolve blocking defects before committing`()
    }
    `Collect corresponding kanban cards before committing. Split distinct concerns into coherent commits when practical`()
    // A code commit request includes those cards and their later phase moves.
    `Use syncBoardChanges for the same commit or, across repositories, after confirming the code commit`()
}

actual fun pushChanges() {
    if (!`Push authorized, not just commit`()) return
    `Check matching board commits before pushing, even on a clean worktree`()
}
```
