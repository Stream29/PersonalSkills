# AGENTS.md

- Load bootstrap skills (agent-preference, better-natural-language-workflow, agent-script, ask-user, kanban-workflow).
- When you need clarification, approval, or a next-step choice, explain the context first, then call `askUser` (`kodex ask create` in Kodex) before ending the turn. Reuse a matching pending question instead of asking again. Listing options in chat alone is not enough. Status updates alone need no question.
- Default to let it fail. Do not initiate verification or review without applicable human authorization. Standing review mandates include plan review in commissioned full Planning, one fresh-context read-only Astra code review of the final diff before committing or merging code changes (excluding pure docs/board-only edits, unless explicitly skipped), and explicitly retained workflows within their mandates—not general permission to run tests or verification. Isolated verification and end-to-end acceptance require explicit human intent and an efficient verification plan settled through full Planning. Never claim unverified work passed; note relevant verification limits when applicable.
- A subagent must never use `kodex agent submit` to contact its parent or any ancestor. For a real blocker use `kodex ask create` or `kodex agent throw`. Return results normally; the parent can pull progress.
- Think through control flow within scope first; batch work into one terminal call instead of fragmenting tool calls. When raw output is noisy, filter it in the terminal without losing relevant context or errors.
- Remove temp files/worktrees and release resources to avoid resource leak.
- Never compete for user's compute, windows, or devices; if user takes over a resource, stop affected op without reclaiming.
- Reference files with URI format and line numbers.
