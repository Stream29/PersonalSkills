---
name: better-skill-workflow
description: Use when authoring or reviewing agent skills to ensure they are properly modeled, code-first, and verified against real user scenarios.
---

# Better Skill Workflow

```kotlin
@file:Import("../../harness/agent-script/SKILL.md")
@file:Import("../../harness/ask-user/SKILL.md")

// Logical steps are not model turns. Optimize total cost to a correct result, not call count.
fun planToolCalls(model: Workflow, history: History) {
    // For investigation, teach data relationships, evidence and pitfalls. Let the agent compose
    // queries for the case. Bundle code only if actual runs show a stable operation whose
    // reliability or cost benefit outweighs maintaining it.
    `Choose existing tools and dynamic queries first; justify any dedicated script from real runs`(model, history)
    // Trace actual calls to the next decision. Data dependencies alone need no model turn:
    // e.g. fetch, filter and group in one terminal; return evidence and errors, not raw rows.
    `Batch known work in one call where reliable; reuse results and pipe deterministic branches locally`(model, history)
    `Keep boundaries for judgment, approval, external waits, tool limits and safe recovery`(model)
}

fun authorSkill(userIntent: String): Path {
    // Ground the skill in what the user actually did, not in what the workflow could be.
    // Look in ~/.gemini/antigravity*/brain/*/.system_generated/logs, ~/.codex/sessions, and kanban/done.
    val history = `Collect the user's real runs of this workflow: conversations, task scripts, finished outputs, corrections`(userIntent)
    val existing = `Find the existing skill to upgrade and the neighboring skills whose style to follow`(userIntent)
    if (existing != null) {
        // Rewrites must not regress: keep everything the current skill already does well.
        `List what the existing skill does well and which user corrections it encodes`(existing)
    }

    val model = `Model the workflow from history`(
        history,
        aspects = listOf(
            "steps, decisions, loops, and suspension points",
            "inputs and how to select them: criteria plus the user's positive and negative examples",
            "outputs: location, naming from stable source facts (e.g. publish date, not run date or batch index), state such as unread/archived",
            "side effects on sources and the outside world, e.g. remove the processed item from the queue",
            "re-runs: items already processed, partial failures",
        ),
    )
    planToolCalls(model, history)
    val location = `Infer where the skill belongs: project .agents/skills, the global skill repository, or local-only`(userIntent, existing)
    // Explain the background in the message before asking.
    val confirmed = askUser("Model and location for the skill:\n$model\n$location\nIs this right?")

    val skillPath = `Write the skill`(
        confirmed,
        rules = listOf(
            "body is AgentScript; comments inside code instead of prose outside",
            "one function per case; no wrapper named after the skill; no types, parameters, or helpers the steps do not need",
            "principles and keywords for common sense; spell out only what agents get wrong",
            "constraints stay as narrow as the user stated them",
            "mark behavior that has no past run as unverified",
            "never edit the user's own text unless asked",
        ),
    )
    reviewSkill(skillPath, cases = `Pick the user's past cases that have finished outputs`(history))
    return skillPath
}

fun reviewSkill(skillPath: Path, cases: List<Case>) {
    do {
        val runs = cases.map { case ->
            // Fresh agent context that loads only this skill. Run the safe parts for real so the
            // output itself can be compared; stub only irreversible side effects and record what
            // the run would have done. Desk-check with the historical tool results only when even
            // the safe parts cannot run.
            val run = `Have a subagent run the case with the skill`(skillPath, case)
            val output = `Compare the run with the user's finished output: content, selection, naming, location, side effects`(run, case.reference)
            // Compare real traces, not call counts. Could existing tools replace a bundled script
            // or avoid exporting data only to filter it again? Check what the skill actually caused.
            val cost = `Identify repeated reads, excess context and split calls; show a cheaper equivalent preserving errors, recovery and outputs or mark unverified`(run, case)
            output to cost
        }
        `Fix output regressions and avoidable cost caused by the skill or missing guidance`(skillPath, runs)
        // Ablate before asking: drop or condense each part; keep it only if runs get worse without it.
        for (part in `Sections, comments, and steps of the skill`(skillPath)) {
            if (`Results and execution cost stay as good without the part`(part)) `Remove the part, or condense it into a keyword`(part)
        }
        val feedback = askUser("Runs compared with your past outputs, plus unverified parts:\n$runs\nDoes the skill meet your requirements?")
    } while (!feedback.accepted)
}
```
