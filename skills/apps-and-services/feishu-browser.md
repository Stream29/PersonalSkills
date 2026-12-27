# Feishu Browser

```kotlin
@file:Import("~/.agents/skills/chrome-devtools-mcp/SKILL.md")

// Entry points: Web Messenger and search, Documents, Knowledge AI, Minutes.
// Multiple browsers (`chrome-devtools` on ThinkPad, `chrome-devtools-xiaoxin` on Xiaoxin) and multiple employers' Feishu tenants may stay logged in; verify target device/endpoint and tenant (`/space/api/user/` -> `tenant_id`) before reading or writing.
// Split large DOM edit scripts into <20s batches to avoid Chrome DevTools RPC timeouts.
// Code blocks render `.code-block-caption-editor` before `.code-block-zone-container`; target `.code-block-zone-container .ace-line`, never bare `.ace-line`.

/** Prefer same-origin APIs via `withChromeTab` over scraping virtualized DOM for read-only doc, wiki, or activity lookups. */
actual fun readFeishuDocsViaApi(target: FeishuTarget) {
    // Reuse a same-origin read-only Feishu tab; if absent, open a lightweight page (never `/next/messenger/` so Messenger does not spin up or auto-read chats).
    withChromeTab(`Same-origin read-only Feishu target; lightweight non-/next/messenger/ page if absent`(target)) { tab ->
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
    }
}

/** Inspect recent document comments across spaces without missing shared docs or hitting dead space-list endpoints. */
actual fun inspectFeishuDocComments(workspace: Workspace, checkNotifications: Boolean) {
    // Reuse a same-origin read-only Feishu tab; if absent, open a lightweight non-`/next/messenger/` page.
    withChromeTab(`Same-origin read-only Feishu target; lightweight non-/next/messenger/ page if absent`(workspace)) { tab ->
        `Verify logged-in employer/tenant via /space/api/user/`(tab, workspace)
        // Never call `/space/api/wiki/v2/space/get_space_list/` (redirects to `www.feishu.cn/404` -> CORS error);
        // discover spaces via `internal-api-space.feishu.cn/space/api/wiki/v2/space/{get,star/get,my_library/get}` plus recent docs.
        val docs = `Collect candidate docs from accessible wiki spaces and /space/api/explorer/recent/list/`(tab)
        // Both `/space/api/commentid/all` and `/space/api/comment/batch?obj_type=22&token=<objToken>` require POST with `application/x-www-form-urlencoded` (not GET or JSON).
        `Batch-fetch comment IDs and threads via form-encoded POST`(tab, docs)
    }
    // Checking reply timestamps across known wiki spaces alone misses resolve/reaction events and docs outside those spaces; also check Docs Assistant notifications.
    if (checkNotifications) readFeishuMessenger(workspace, focusThread = "Docs Assistant")
}

/** Use for new docs or full imports where keeping an existing wiki URL or comments is unnecessary. */
actual fun importMarkdownToFeishuDoc(localMarkdown: MarkdownFile, destination: FeishuSpace): FeishuDoc {
    `Verify logged-in employer/tenant matches`(destination)
    `Prepare or edit local markdown if needed`(localMarkdown)
    val doc = `Upload markdown to Feishu`(localMarkdown, destination)
    withChromeTab(TabTarget(destination, doc)) { tab ->
        `Verify logged-in employer/tenant via /space/api/user/`(tab, destination)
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
actual fun editFeishuDocInPlace(targetDoc: FeishuDoc) {
    withChromeTab(TabTarget(targetDoc)) { tab ->
        `Verify logged-in employer/tenant via /space/api/user/`(tab, targetDoc)
        val snapshot = `Fetch client_vars via same-origin fetch`(tab)
        // Cutting all text in a block detaches inline `comment-id-*` spans; check `apool` and edit around commented spans.
        `Update text blocks preserving existing comment spans`(tab, snapshot)
        `Update code blocks via .code-block-zone-container .ace-line`(tab)
        if (`needs new or rebuilt table`) createNativeTable(tab, source = `Target Markdown table`, insertAfter = `Anchor block`)
        `Verify via client_vars after save: no new sheets, new/rebuilt table widths ~800px, no unintended bold headers, comments intact, missing blocks == 0`(tab)
    }
}

/** Never paste HTML <table> (creates `sheet`); build a native `table` block from source truth. */
private fun createNativeTable(docTab: ChromeTab, source: MarkdownTable, insertAfter: Block) {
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

/** Read Web Messenger via `withChromeTab`, letting it choose a non-disruptive reusable tab or an isolated temp tab. */
actual fun readFeishuMessenger(targetWorkspace: Workspace, focusThread: String?) {
    // Pass device, workspace, target thread, and read scope; let `withChromeTab` inspect existing pages first.
    withChromeTab(`Feishu Messenger target and read scope`(targetWorkspace, focusThread)) { tab ->
        // Verify before reads or cleanup so auth/tenant failures stop without running cleanup interactions.
        `Verify logged-in employer/tenant via /space/api/user/`(tab, targetWorkspace)
        if (tab.isOwnedTemp) {
            try {
                // Confirm feeds rendered before trusting empty results (hydration lag or a stale session on another device can yield `feedCount == 0`).
                `Verify Messenger feed list rendered before trusting empty results`(tab)
                `Read target threads, search results, or Docs Assistant notifications`(tab, focusThread)
            } finally {
                if (`Still our owned temporary page and not taken over`(tab)) {
                    // Clear active chat state so a later Messenger open cannot restore the chat and auto-mark incoming messages as read.
                    `Remove sessionStorage keys: activeFeed, FEED_ACTIVE_ID, lark_messenger_saved_state, chatSubscribeHolders, NAVIGATION_TO_CACHE`(tab)
                    `Navigate to /next/messenger/ and verify no active chat composer remains open`(tab)
                }
            }
        } else {
            // Borrowed tab: read existing DOM or same-origin data only without touching search, chats, storage, or URL.
            // Do not pass off a partial visible snippet as a complete result; if switching chats or UI changes are needed,
            // check other non-disruptive pages first and fall back to an isolated temp tab via `withChromeTab`.
            `Verify Messenger feed list rendered before trusting empty results`(tab)
            `Read complete requested scope from existing DOM or same-origin data without modifying the page`(tab, focusThread)
        }
    }
}
```
