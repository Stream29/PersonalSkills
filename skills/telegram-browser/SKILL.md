---
name: telegram-browser
description: Use Telegram Web through browser on xiaoxin via chrome-devtools-xiaoxin
---

# Telegram Browser

```kotlin
// Telegram Web (`https://web.telegram.org/k/`) runs on xiaoxin Chrome (`kodex chrome-devtools-xiaoxin`), not ThinkPad's `chrome-devtools`.
// Selectors below target Telegram Web K (`/k/`); if redirected to Web A (`/a/`), adapt before querying DOM.
// Default read-only: never send messages, react, mark read, or change settings unless the user explicitly asks.
// Never steal focus or disturb the user's browser: pass `bringToFront = false`, reuse the existing Telegram Web tab (close only if you opened a new one), and restore the original DevTools `select_page` on exit.
// If Telegram Web is logged out or prompts for QR/2FA/verification, stop immediately and report; never bypass authentication.

/** Read a DM, group, or Forum topic on Telegram Web without leaving any conversation open afterward. */
fun readTelegramChat(target: ChatTarget) {
    val originalPageId = `List pages on kodex chrome-devtools-xiaoxin and record the currently selected pageId`()
    // Branch "no existing Telegram Web tab -> open background tab to https://web.telegram.org/k/ and close on exit" is unverified.
    val (tab, openedByUs) = `Reuse existing web.telegram.org tab or open unfocused background tab`()
    try {
        `Verify logged-in Telegram Web session; stop if QR or login screen appears`(tab)
        // Confirm target by peerId, @username, and chat type (1-on-1 DM vs group vs Forum); do not confuse a DM with a group whose preview starts with that person's name.
        // Prefer clicking directly from pinned or visible `#column-left` items without touching the search box.
        `Open target chat (and target topic if Forum; close Group Info drawer if it blocks reading)`(tab, target)
        `Scroll within #column-center to read chronological messages, timestamps, replies, links, and media/sticker markers`(tab)
    } finally {
        leaveTelegramChatCleanly(tab, openedByUs, originalPageId)
    }
}

/** Exit any open Telegram Web K conversation completely so subsequent incoming messages are never auto-marked as read. */
fun leaveTelegramChatCleanly(tab: TelegramTab, openedByUs: Boolean, originalPageId: Int) {
    if (openedByUs) {
        `Close tab opened by us`(tab) // unverified
    } else {
        `Clear left search box if touched and close right-side Group Info drawer if open`(tab)
        // Nested Forum topics may need multiple Escape presses to return to the root chat list.
        `Press Escape up to 5 times until location.hash == "" and URL is https://web.telegram.org/k/`(tab)
        // Telegram Web K clears `.bubble[data-mid]` on Escape but still retains a recycled `#column-center .chat` DOM node;
        // always reload root `https://web.telegram.org/k/` to flush cached chat DOM and active subscriptions.
        `Reload root URL via navigate_page(type = "reload")`(tab)
        `Verify via DOM and a11y snapshot: hash == "", no active #column-left item, #column-center .top .peer-title == null, #column-center .bubble[data-mid] count == 0`(tab)
    }
    `Restore DevTools selection to originalPageId with bringToFront = false`(originalPageId)
}
```
