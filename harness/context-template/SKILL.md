---
name: context-template
description: Use when asked to initialize project context management.
---

# Context Template

```kotlin
// Projects own their context and project-specific skills. Refer to shared skills by name through ~/.agents/skills/.
enum class ContextComponent(val skill: String, vararg val paths: String) {
    Checklists("checklist-workflow", "checklist/"),
    Kanban(
        "kanban-workflow",
        "kanban/Draft.md", // User draft space
        "kanban/discussion/", "kanban/planning/", "kanban/executable/", "kanban/active/", "kanban/done/",
    ),
    AgentScript("agent-script"),
    Resources("shared-context-workflow", "resources/"),
}

// actual: SKILL.md
expect fun InitContextTemplate(
    codeRepo: GitRepo,
    selected: Set<ContextComponent>,
    useBuildWrapper: Boolean = false,
): GitRepo

actual fun InitContextTemplate(
    codeRepo: GitRepo,
    selected: Set<ContextComponent>,
    useBuildWrapper: Boolean,
): GitRepo {
    // Use codeRepo directly by default; create a wrapper only with explicit user confirmation
    // when code must remain an independent Git repository or context cannot be managed inside it.
    val root = if (useBuildWrapper) {
        require(`Confirmed by user`())
        // Place only the selected template parts and their history in Build<ProjectName>,
        // and add the code repository as a direct child submodule.
        val wrapper = `Create Git repository for template parts and their history`("Build${codeRepo.name}")
        wrapper.addSubmodule(codeRepo, path = codeRepo.name)
        wrapper
    } else {
        codeRepo
    }

    // Use the agent's shared installation (~/.agents/skills/<name>/SKILL.md). Never vendor, symlink
    // or add shared skills as project submodules. A missing skill belongs in the personal agent home.
    for (component in selected) {
        `Create only missing context paths, adapting to the existing project layout`(root, component.paths)
        `Reference the shared skill by name in project guidance without duplicating its instructions`(root, component.skill)
    }
    return root
}
```
