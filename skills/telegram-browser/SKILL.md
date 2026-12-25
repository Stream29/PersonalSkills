---
name: telegram-browser
description: Use Telegram Web through browser on xiaoxin via chrome-devtools-xiaoxin
---

# Telegram Browser

```kotlin
// Telegram Web (`https://web.telegram.org/k/`) runs on xiaoxin Chrome (`kodex chrome-devtools-xiaoxin`), not ThinkPad's `chrome-devtools`.
// Selectors below target Telegram Web K (`/k/`); if redirected to Web A (`/a/`), adapt before querying DOM.
// Default read-only: never send messages, react, mark read, or change settings unless the user explicitly asks.
// On-demand tab lifecycle: open an unfocused background tab to `https://web.telegram.org/k/` (`bringToFront = false`) only when needed, close it immediately in `finally`, and restore the original DevTools `select_page` without `bringToFront`. Never keep Telegram Web parked open long-term, and never steal or close tabs the user already had open.
// If Telegram Web is logged out or prompts for QR/2FA/verification, stop immediately and report; never bypass authentication.

/** Read a DM, group, or Forum topic on Telegram Web in an on-demand background tab and close it immediately afterward. */
fun readTelegramChat(target: ChatTarget) {
    val originalPageId = `List pages on kodex chrome-devtools-xiaoxin and record the currently selected pageId`()
    // Opening and closing a fresh Telegram Web tab on demand is unverified in a live run.
    val tab = `Open unfocused background tab to https://web.telegram.org/k/ with bringToFront = false`()
    try {
        `Verify logged-in Telegram Web session; stop if QR or login screen appears`(tab)
        // Confirm target by peerId, @username, and chat type (1-on-1 DM vs group vs Forum); do not confuse a DM with a group whose preview starts with that person's name.
        // Prefer clicking directly from pinned or visible `#column-left` items without touching the search box.
        `Open target chat (and target topic if Forum; close Group Info drawer if it blocks reading)`(tab, target)
        `Scroll within #column-center to read chronological messages, timestamps, replies, links, and media/sticker markers`(tab)
    } finally {
        leaveTelegramChatCleanly(tab, originalPageId)
    }
}

/** Exit any open Telegram Web K conversation before closing the tab so no chat remains active to auto-mark incoming messages as read. */
fun leaveTelegramChatCleanly(tab: TelegramTab, originalPageId: Int) {
    `Clear left search box if touched and close right-side Group Info drawer if open`(tab)
    // Nested Forum topics may need multiple Escape presses to return to the root chat list.
    `Press Escape up to 5 times until location.hash == "" and URL is https://web.telegram.org/k/`(tab)
    `Close tab opened by us`(tab) // unverified
    `Restore DevTools selection to originalPageId with bringToFront = false`(originalPageId)
}
```
