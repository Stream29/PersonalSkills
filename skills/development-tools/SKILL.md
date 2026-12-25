---
name: development-tools
description: Python/uv, Node.js/nvm, Gradle, IntelliJ IDEA (`kodex idea`). IDE collaboration on all code projects. Isolated Sway GUI, not desktop control.
---

# Development Tools

```kotlin
// actual: SKILL.md
expect fun loadToolGuides(work: Work)

actual fun loadToolGuides(work: Work) = `Read and apply only matching guides below in one batch.
    Include idea-mcp.md for IntelliJ IDEA (kodex idea), toolchain-preference.md for Python or Node.js`(work)

// actual: ide-collaboration.md
// All code projects.
expect fun collaborateWithIde(project: Project)

// actual: gradle.md
expect fun RunGradle(vararg args: String): BuildResult

// actual: sway-use.md
// Isolated Sway GUI only, not the user's desktop.
expect fun ControlSwayGui(goal: GuiGoal)
```
