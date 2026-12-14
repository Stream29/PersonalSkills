---
name: personal-agent-home
description: Use to edit the user's personal coding agent home configuration, especially AGENTS.md rules and skills, for Codex, OpenCode, Claude Code, Antigravity.
---

# Personal Agent Home

Canonical global rules source: [assets/AGENTS.md](assets/AGENTS.md) (read when editing rules).

```kotlin
/** Share rules and skills via absolute symlinks through ~/.agents, never copies. */
fun syncPersonalAgentHome(repoRoot: Path, agents: List<CodingAgent>) {
    val root = repoRoot.toAbsolutePath()
    val sharedHome = "~/.agents"
    val sharedSkills = "$sharedHome/skills" // Store machine-local shared skills directly here

    symlink(target = "$root/skills/personal-agent-home/assets/AGENTS.md", link = "$sharedHome/AGENTS.md")
    for (skill in `Skill dirs under`(root, "skills", "harness", "devices")) {
        symlink(target = skill, link = "$sharedSkills/${skill.name}")
    }
    `Remove broken symlinks in`(sharedSkills)

    for (agent in agents) {
        // Antigravity uses ~/.gemini/config/{AGENTS.md,skills} (not ~/.gemini/antigravity-cli/skills).
        val paths = `Discover agent-specific config paths`(agent)
        symlink(target = "$sharedHome/AGENTS.md", link = paths.rulesFile)
        symlink(target = sharedSkills, link = paths.skillsDir)
    }
}
```
