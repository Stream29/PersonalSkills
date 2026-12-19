---
name: feishu-browser
description: Use Feishu/Lark through browser
---

# Feishu Browser

```kotlin
// Entry points: Web Messenger and search, Documents, Knowledge AI, Minutes.
// Account caveat: multiple employers' Feishu accounts may stay logged in with different tenant permissions.
// Never steal the user's active tab: keep temporary tabs unfocused (no bringToFront) and close only tabs you opened.
// Split large DOM edit scripts into <20s batches to avoid Chrome DevTools RPC timeouts.
// Code blocks render `.code-block-caption-editor` before `.code-block-zone-container`; target `.code-block-zone-container .ace-line`, never bare `.ace-line`.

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

/** Read Web Messenger without leaving an active chat open to auto-mark incoming messages as read. */
fun readFeishuMessenger(targetWorkspace: Workspace) {
    `Verify logged-in employer/tenant matches`(targetWorkspace)
    val tab = `Reuse existing unfocused Messenger tab (keep open on exit) or open unfocused background tab (close on exit)`(targetWorkspace)
    `Read target threads or search results`(tab)
    // Navigating to `/next/messenger/` alone keeps the active chat open via sessionStorage; reloading a deep-linked chat URL also reopens it.
    `Remove sessionStorage keys: activeFeed, FEED_ACTIVE_ID, lark_messenger_saved_state, chatSubscribeHolders, NAVIGATION_TO_CACHE`(tab)
    `Navigate or reload to /next/messenger/ and verify no active chat composer remains open`(tab)
}
```
