---
name: personal-agent-home
description: Use to edit the user's personal coding agent home configuration, especially AGENTS.md rules and skills, for Codex, OpenCode, Claude Code, Antigravity.
---

# Personal Agent Home

Canonical global rules source: [assets/AGENTS.md](assets/AGENTS.md) (read when editing rules).

```kotlin
// actual: SKILL.md
expect fun syncPersonalAgentHome(repoRoot: Path, agents: List<CodingAgent>)

/** Share rules and skills via absolute symlinks through ~/.agents, never copies. */
actual fun syncPersonalAgentHome(repoRoot: Path, agents: List<CodingAgent>) {
    val root = repoRoot.toAbsolutePath()
    val sharedHome = "~/.agents"
    val sharedSkills = "$sharedHome/skills" // Store machine-local shared skills directly here

    // Initialize the private submodule before replacing or retiring any links.
    require((root / "skills/devices/SKILL.md").isFile)
    symlink(target = "$root/skills/personal-agent-home/assets/AGENTS.md", link = "$sharedHome/AGENTS.md")
    for (skill in `Immediate directories containing SKILL.md under`(root, "skills", "harness")) {
        symlink(target = skill, link = "$sharedSkills/${skill.name}")
    }
    `Remove only stale links owned by this checkout, never machine-local skills or other checkouts`(sharedSkills, root)

    for (agent in agents) {
        // Antigravity uses ~/.gemini/config/{AGENTS.md,skills} (not ~/.gemini/antigravity-cli/skills).
        val paths = `Discover agent-specific config paths`(agent)
        symlink(target = "$sharedHome/AGENTS.md", link = paths.rulesFile)
        symlink(target = sharedSkills, link = paths.skillsDir)
    }
}
```
