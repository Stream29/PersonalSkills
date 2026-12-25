---
name: feishu-browser
description: Use Feishu/Lark through browser
---

# Feishu Browser

```kotlin
// Entry points: Web Messenger and search, Documents, Knowledge AI, Minutes.
// Multiple browsers (`chrome-devtools` on ThinkPad, `chrome-devtools-xiaoxin` on Xiaoxin) and multiple employers' Feishu tenants may stay logged in; verify target device and tenant (`/space/api/user/` -> `tenant_id`) before reading or writing.
// On-demand tab lifecycle: open an unfocused background tab (`bringToFront = false`) only when needed, close it immediately in `finally`, and restore the prior DevTools `select_page` without `bringToFront`. Never keep Feishu tabs parked open long-term, and never steal, navigate, or close tabs the user already had open.
// Split large DOM edit scripts into <20s batches to avoid Chrome DevTools RPC timeouts.
// Code blocks render `.code-block-caption-editor` before `.code-block-zone-container`; target `.code-block-zone-container .ace-line`, never bare `.ace-line`.

/** Prefer same-origin APIs in an on-demand background Feishu tab over scraping virtualized DOM for read-only doc, wiki, or activity lookups. */
fun readFeishuDocsViaApi(target: FeishuTarget) {
    // Open a lightweight same-origin Feishu page (not `/next/messenger/`) so API reads do not spin up Messenger or auto-read chats.
    val (tab, originalPageId) = `Open unfocused background tab on target Feishu origin without bringToFront`(target)
    try {
        // Stop without switching accounts if unauthenticated or `/space/api/user/` `tenant_id` does not match.
        `Verify logged-in employer/tenant via /space/api/user/`(tab, target)
        when (target) {
            is WikiOrDocx -> {
                val objToken = if (target.isWiki) `Resolve obj_token via /space/api/wiki/v2/tree/get_node/?wiki_token=...`(tab, target) else target.token
                // Paginate when document blocks exceed `limit=200`.
                `Fetch blocks and metadata via /space/api/docx/pages/client_vars?id=<objToken>&mode=7&limit=200`(tab, objToken)
            }
            is WikiSpace -> `Fetch node tree via /space/api/wiki/v2/tree/get_info/?space_id=...`(tab, target)
            is RecentActivity -> `Fetch recent docs via /space/api/explorer/recent/list/ reusing observed page query params`(tab, target)
        }
    } finally {
        `Close tab and restore originalPageId without bringToFront`(tab, originalPageId)
    }
}

/** Inspect recent document comments across spaces without missing shared docs or hitting dead space-list endpoints. */
fun inspectFeishuDocComments(workspace: Workspace, checkNotifications: Boolean = true) {
    val (tab, originalPageId) = `Open unfocused background tab on target Feishu origin without bringToFront`(workspace)
    try {
        `Verify logged-in employer/tenant via /space/api/user/`(tab, workspace)
        // Never call `/space/api/wiki/v2/space/get_space_list/` (redirects to `www.feishu.cn/404` -> CORS error);
        // discover spaces via `internal-api-space.feishu.cn/space/api/wiki/v2/space/{get,star/get,my_library/get}` plus recent docs.
        val docs = `Collect candidate docs from accessible wiki spaces and /space/api/explorer/recent/list/`(tab)
        // Both `/space/api/commentid/all` and `/space/api/comment/batch?obj_type=22&token=<objToken>` require POST with `application/x-www-form-urlencoded` (not GET or JSON).
        `Batch-fetch comment IDs and threads via form-encoded POST`(tab, docs)
    } finally {
        `Close tab and restore originalPageId without bringToFront`(tab, originalPageId)
    }
    // Checking reply timestamps across known wiki spaces alone misses resolve/reaction events and docs outside those spaces; also check Docs Assistant notifications.
    if (checkNotifications) readFeishuMessenger(workspace, focusThread = "Docs Assistant")
}

/** Use for new docs or full imports where keeping an existing wiki URL or comments is unnecessary. */
fun importMarkdownToFeishuDoc(localMarkdown: MarkdownFile, destination: FeishuSpace): FeishuDoc {
    `Verify logged-in employer/tenant matches`(destination)
    `Prepare or edit local markdown if needed`(localMarkdown)
    val doc = `Upload markdown to Feishu`(localMarkdown, destination)
    `Open doc in unfocused background tab`(doc).use { tab ->
        `Reconstruct Mermaid diagrams as native Feishu diagrams`(tab)
        // Markdown upload turns tables into embedded spreadsheets (`sheet`), not native document tables (`table`).
        for (sheet in `Find imported sheet tables`(tab)) {
            createNativeTable(tab, source = localMarkdown.tableFor(sheet), insertAfter = sheet)
            `Delete replaced sheet block`(tab, sheet)
        }
        `Fix corrupted formatting such as code blocks via .code-block-zone-container .ace-line`(tab)
        `Verify via client_vars after save: zero sheets, table widths ~800px, no unintended bold headers`(tab)
    }
    return doc
}

/** Prefer in-place edits on existing wiki docs to keep wiki URL, comments, native diagrams, and tables intact. */
fun editFeishuDocInPlace(targetDoc: FeishuDoc) {
    `Verify logged-in employer/tenant matches`(targetDoc)
    `Open doc in unfocused background tab`(targetDoc).use { tab ->
        val snapshot = `Fetch client_vars via same-origin fetch`(tab)
        // Cutting all text in a block detaches inline `comment-id-*` spans; check `apool` and edit around commented spans.
        `Update text blocks preserving existing comment spans`(tab, snapshot)
        `Update code blocks via .code-block-zone-container .ace-line`(tab)
        if (`needs new or rebuilt table`) createNativeTable(tab, source = `Target Markdown table`, insertAfter = `Anchor block`)
        `Verify via client_vars after save: no new sheets, new/rebuilt table widths ~800px, no unintended bold headers, comments intact, missing blocks == 0`(tab)
    }
}

/** Never paste HTML <table> (creates `sheet`); build a native `table` block from source truth. */
fun createNativeTable(docTab: FeishuTab, source: MarkdownTable, insertAfter: Block) {
    // Grid picker label is `<cols> x <rows>` (not `<rows> x <cols>`).
    `Insert native table below insertAfter via Insert Below -> Table grid picker`(docTab, insertAfter, source)
    // Right-clicking an unfocused cell opens the global menu.
    `Grow rows with Tab on last cell if needed`(docTab, source.rows.size)
    // Virtualized tables unmount top rows on `scrollIntoView({block: 'center'})`.
    `Scroll table into view with block = start`(docTab)
    for (cell in source.cellsInRowMajorOrder) {
        // Do not bold table headers unless source explicitly bolds them.
        `Fill cell preserving inline code and links`(docTab, cell)
        // Pasting Feishu wiki links triggers async mention conversion that steals focus.
        if (cell.hasWikiLink) `Wait ~900ms before moving focus`(docTab)
    }
    // Grid-created tables initialize every column to 100px; re-scroll to top if tall so resizers stay mounted.
    `Scroll to table start and drag .resizer-line-hotzone handles proportionally to ~800px total width`(docTab)
}

/** Read Web Messenger in an on-demand background tab, clear active chat state, and close the tab immediately afterward. */
fun readFeishuMessenger(targetWorkspace: Workspace, focusThread: String? = null) {
    val (tab, originalPageId) = `Open unfocused background tab to /next/messenger/ without bringToFront`(targetWorkspace)
    try {
        `Verify logged-in employer/tenant via /space/api/user/`(tab, targetWorkspace)
        // Confirm feeds rendered before trusting empty results (hydration lag or a stale session on another device can yield `feedCount == 0`).
        `Verify Messenger feed list rendered before trusting empty results`(tab)
        `Read target threads, search results, or Docs Assistant notifications`(tab, focusThread)
    } finally {
        // Clear active chat state before closing so a later Messenger open cannot restore the chat and auto-mark incoming messages as read.
        `Remove sessionStorage keys: activeFeed, FEED_ACTIVE_ID, lark_messenger_saved_state, chatSubscribeHolders, NAVIGATION_TO_CACHE`(tab)
        `Navigate to /next/messenger/ and verify no active chat composer remains open`(tab)
        `Close tab and restore originalPageId without bringToFront`(tab, originalPageId)
    }
}
```
