---
name: apps-and-services
description: Use Feishu/Lark (飞书) on the web, read Telegram Web or cast to 纯K (ChunK KTV). AI image/video generation and editing via Google Flow (Scenebuilder, Flow Agent, custom tools).
---

# Apps and Services

```kotlin
// actual: SKILL.md
expect fun loadAppGuides(work: Work)

actual fun loadAppGuides(work: Work) = `Match the requested apps and operations below. Read only their
    actual guides in one batch; apply each guide's prerequisites and limits before acting`(work)

// actual: feishu-browser.md
expect fun readFeishuDocsViaApi(target: FeishuTarget)
expect fun inspectFeishuDocComments(workspace: Workspace, checkNotifications: Boolean = true)
expect fun importMarkdownToFeishuDoc(localMarkdown: MarkdownFile, destination: FeishuSpace): FeishuDoc
expect fun editFeishuDocInPlace(targetDoc: FeishuDoc)
expect fun readFeishuMessenger(targetWorkspace: Workspace, focusThread: String? = null)

// actual: google-flow.md
expect fun openFlowStudio(): FlowProject
expect fun generateOrEditAsset(project: FlowProject, prompt: String, kind: AssetKind): Asset
expect fun manageProjectAssets(project: FlowProject, query: String)
expect fun buildSceneTimeline(project: FlowProject, clips: List<VideoClip>): SceneVideo
expect fun orchestrateWithAgentAndTools(project: FlowProject, goal: String)

// actual: telegram-browser.md
expect fun readTelegramChat(target: ChatTarget)

// actual: chunk-ktv-cast.md
expect fun castToChunK(room: String)
expect fun stopChunKCast(room: String)
```
