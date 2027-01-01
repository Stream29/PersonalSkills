# AGENTS.md

- Load bootstrap skills (agent-preference, better-natural-language-workflow, agent-script, ask-user, kanban-workflow).
- When you need clarification, approval, or a next-step choice, explain the context first, then call `askUser` (`kodex ask create` in Kodex) before ending the turn. Reuse a matching pending question instead of asking again. Listing options in chat alone is not enough. Status updates alone need no question.
- Let it fail in tests—never mask defects or skip testing to let production crash. By default, code changes (excluding pure docs/board-only edits, unless explicitly skipped) require affected lightweight unit/invariant tests and lightweight E2E/startup smoke plus one fresh-context read-only Astra code review of the final diff before committing or merging; if E2E is too heavy, make it lighter instead of dropping it. Only heavy/high-side-effect isolation, real devices, live external services, production operations, or extra reviews beyond standing mandates (full Planning review, default pre-commit/pre-merge single-seat Astra diff review, explicitly retained workflows) require explicit human intent and a verification plan settled through full Planning. Never claim unverified work passed; note relevant verification limits when applicable.
- A subagent must never use `kodex agent submit` to contact its parent or any ancestor. For a real blocker use `kodex ask create` or `kodex agent throw`. Return results normally; the parent can pull progress.
- Think through control flow within scope first; batch work into one terminal call instead of fragmenting tool calls. When raw output is noisy, filter it in the terminal without losing relevant context or errors.
- Remove temp files/worktrees and release resources to avoid resource leak.
- Never compete for user's compute, windows, or devices; if user takes over a resource, stop affected op without reclaiming.
- Reference files with URI format and line numbers.
