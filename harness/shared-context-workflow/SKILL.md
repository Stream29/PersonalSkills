---
name: shared-context-workflow
description: Use when collecting or maintaining reusable external resources.
---

# Shared Context Workflow

Reuse existing project resource locations and formats; confirm any new location with the user.

```kotlin
// actual: SKILL.md
expect fun cacheExternalResource(source: ExternalSource, cacheDir: Path): CacheFile
expect fun referenceRepository(repoUrl: String, resourcesDir: Path, purposeNote: String? = null): GitRepo

actual fun cacheExternalResource(source: ExternalSource, cacheDir: Path): CacheFile {
    val existing = cacheDir.findCacheFor(source)
    if (existing == null || existing.`needs newer or missing content`()) {
        val fetched = source.fetch()
        // Prefer Markdown for new text caches; distinguish original content vs excerpts/summaries.
        return `Write or refresh content and metadata together`(
            target = existing ?: cacheDir.resolveMarkdown(source),
            content = fetched,
            metadata = Metadata(source.links, source.versionOrDate, now(), fetched.coverage),
        )
    }
    return existing
}

/** Read-only by default; modify reference repositories only when explicitly requested. */
actual fun referenceRepository(repoUrl: String, resourcesDir: Path, purposeNote: String?): GitRepo {
    val repoDir = resourcesDir.resolve(repoUrl.repoName) // Match repository name
    return repoDir.existingRepoOrNull() ?: run {
        val repo = `Add as Git submodule when appropriate or clone`(repoUrl, repoDir)
        if (purposeNote != null) `Record purpose note`(repo, purposeNote)
        repo
    }
}
```
