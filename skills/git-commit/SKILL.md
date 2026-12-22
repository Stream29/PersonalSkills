---
name: git-commit
description: Use when considering, creating or pushing Git commits.
---

# Git Commit

- Create Git commits only when explicitly requested.
- A code commit request includes its corresponding kanban changes. Collect the cards before committing. Use [syncBoardChanges](../../harness/kanban-workflow/SKILL.md) for the same commit or, across repositories, after confirming the code commit. Include later phase moves under the same grant.
- Commit permission alone does not authorize pushing. On a later push request, check the matching board commits even if the worktree is clean.
- Split distinct concerns into semantically coherent commits whenever practical.
