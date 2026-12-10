---
name: agent-preference
description: Use when creating or spawning sessions or subagents to apply the user's default CLI, runner, provider, and model preferences.
---

# Agent Preference

```kotlin
// Defaults below apply unless the user overrides them.
// Always resolve provider and ACP profile IDs dynamically; never hardcode UUIDs.

/** Always use `kodex agent spawn`; never use host built-in subagent tools (e.g. `invoke_subagent`). */
fun spawnSubagent() {
    val providerId = `Resolve "code4ai" provider ID from`(sh("kodex provider list"))
    `Run kodex agent spawn`(
        provider = providerId,
        model = "gpt-6.2-sol",
        reasoningEffort = "high",
    )
}

/** Always use `kodex session spawn`. */
fun spawnSession(targetEnv: Environment = CurrentEnvironment) {
    val agyClientId = `Find online agy ACP profile ID for`(targetEnv, sh("kodex acp client list"))
    if (agyClientId != null) {
        `Run kodex session spawn`(
            acpClient = agyClientId,
            acpConfig = listOf("model=gemini-4-neon", "thought_level=high"),
        )
    } else {
        // unverified: no past run for environments without an agy profile
        val providerId = `Resolve "code4ai" provider ID from`(sh("kodex provider list"))
        `Run kodex session spawn`(
            provider = providerId,
            model = "gpt-6.2-sol",
            reasoningEffort = "high",
        )
    }
}
```
