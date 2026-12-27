# Telegram Browser

```kotlin
@file:Import("~/.agents/skills/chrome-devtools-mcp/SKILL.md")

// Telegram Web (`https://web.telegram.org/k/`) runs on xiaoxin Chrome (`kodex chrome-devtools-xiaoxin`), not ThinkPad's `chrome-devtools`.
// Selectors below target Telegram Web K (`/k/`); if redirected to Web A (`/a/`), adapt before querying DOM.
// Default read-only: never send messages, react, mark read, or change settings unless the user explicitly asks.
// If Telegram Web is logged out or prompts for QR/2FA/verification, stop immediately and report; never bypass authentication.

/** Read a DM, group, or Forum topic on Telegram Web via `withChromeTab`. */
actual fun readTelegramChat(target: ChatTarget) {
    // Pass device, target chat, and read scope; let `withChromeTab` inspect existing pages first.
    withChromeTab(`Telegram Web target and read scope on kodex chrome-devtools-xiaoxin`(target)) { tab ->
        // Verify before chat interactions or cleanup so QR/login/2FA failures stop without running cleanup interactions.
        `Verify logged-in Telegram Web session; stop if QR or login screen appears`(tab)
        if (tab.isOwnedTemp) {
            try {
                // Confirm target by peerId, @username, and chat type (1-on-1 DM vs group vs Forum); do not confuse a DM with a group whose preview starts with that person's name.
                // Prefer clicking directly from pinned or visible `#column-left` items without touching the search box.
                `Open target chat (and target topic if Forum; close Group Info drawer if it blocks reading)`(tab, target)
                `Scroll within #column-center to read chronological messages, timestamps, replies, links, and media/sticker markers`(tab)
            } finally {
                if (`Still our owned temporary page and not taken over`(tab)) leaveTelegramChatCleanly(tab)
            }
        } else {
            // Borrowed tab: read existing DOM or same-origin data only without touching search, chats, drawers, or URL.
            // Do not pass off a partial visible snippet as a complete result; if switching chats/topics or UI changes are needed,
            // check other non-disruptive pages first and fall back to an isolated temp tab via `withChromeTab`.
            `Confirm target by peerId, @username, chat type, and Forum topic if applicable`(tab, target)
            `Read complete requested scope from existing DOM or same-origin data without modifying the page`(tab, target)
        }
    }
}

/** Exit any open Telegram Web K conversation in an owned temp tab so no chat remains active to auto-mark incoming messages as read. */
private fun leaveTelegramChatCleanly(tab: ChromeTab) {
    // Skip Web K cleanup when running on Telegram Web A (`/a/`).
    if (!`Is Telegram Web K (/k/)`(tab)) return
    `Clear left search box if touched and close right-side Group Info drawer if open`(tab)
    // Nested Forum topics may need multiple Escape presses to return to the root chat list.
    `Press Escape up to 5 times until location.hash == "" and URL is https://web.telegram.org/k/`(tab)
}
```
