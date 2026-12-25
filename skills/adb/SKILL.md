---
name: adb
description: "Android ADB/scrcpy automation: virtual displays, UI navigation, text entry, and cleanup."
---

# ADB

```kotlin
// actual: SKILL.md
expect fun acquireDisplay(pkg: String? = null, size: String = "720x1280/240"): Display
expect fun navigateUi(d: Display, goal: UiGoal)
expect fun enterText(d: Display, goal: TextGoal)

// Pin one display (`0`, or `-d <id>` + SurfaceFlinger `sfId` for `screencap -d`); yield if user takes over.
// No IME switch, clipboard read/write, or helper install without explicit authorization.

// Wrap the task in `acquireDisplay(...).use` to clean owned virtual displays & temps on every exit (roll back on failure).
actual fun acquireDisplay(pkg: String?, size: String): Display {
    // Cache `adb`, `-s <serial>`, and lazy `scrcpy`/`scrcpy-server` (`$PATH`, `~/Android/Sdk/platform-tools`, `~/.local/share/scrcpy-*`).
    // One shell call: diff `Display Id=` & `SurfaceFlinger --display-id` around `scrcpy --no-window --no-audio
    // --no-clipboard-autosync --record=/dev/null --record-format=mkv --new-display=$size [--start-app=$pkg]`; bounded poll, stop if ambiguous.
    val d = `Reuse display or launch virtual display -> (id, sfId, pid)`(pkg, size)
    // Never guess `MainActivity` or bare `am start -a MAIN -c LAUNCHER -p`; resolve `pkg/activity` via
    // `cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.LAUNCHER $pkg | tail -n 1`.
    if (pkg != null && !d.appStarted) d.`am start --display <id> -n <resolved> & confirm pkg`(pkg)
    return d
}

actual fun navigateUi(d: Display, goal: UiGoal) {
    // `uiautomator dump` first (works on focused virtual displays; verify root bounds/pkg match `d`); fall back to
    // `screencap -d <sfId>` on `could not get idle state`, mismatch, or Canvas/WebView.
    // Never pipe `dumpsys` to `| head`/`grep -m1`/`grep -q` under `pipefail` (`Broken pipe`); filter via `awk`/host.
    var s = d.`observe UI`()
    for (step in 1..goal.maxSteps) {
        if (goal.isSatisfiedBy(s)) return
        // Batch deterministic UI actions only (text via `enterText`, never submit/send/buy); re-observe on transitions/dialogs.
        val next = d.`run UI batch & observe`(s, goal)
        if (`Stalled 2 rounds`(s, next)) return
        s = next
    }
}

actual fun enterText(d: Display, goal: TextGoal) {
    // Clean only this call's temps (`scrcpy-server`/`adb forward`/`/data/local/tmp/`/dumps); restore backed-up clipboard only if unchanged (else report).
    withTempInputScope {
        // Non-ASCII read-only search (not exact-text): try known read-only Intent/filter first (no speculative enum); return only if verified.
        if (goal.isReadOnlySearch && !goal.requiresExactText && !goal.isPlainAscii &&
            `Try known read-only search entry & verify`(d, goal)
        ) return

        // Plain ASCII or distinct ASCII search term (unverified: pinyin) -> `input [-d <id>] text` preserving spaces.
        // Non-ASCII exact text (never substitute): one isolated read-only probe per task keeping stdout/stderr & exit code
        // (never mask `No shell command implementation.` via `;`/`| head`). Authorized bridges:
        // 1. Clipboard paste (auth required; skip secrets—shared/OEM history risk; back up via `GET_CLIPBOARD` `>BB 8,0` in memory only if read-authorized, never log):
        //    Verified Android 16/HyperOS 3 (`scrcpy 4.1`): `app_process` `scrcpy-server` (`video=false audio=false control=true tunnel_forward=true clipboard_autosync=false`),
        //    `SET_CLIPBOARD` (`>BQ?I<N>s`, 9, paste=false) + `ACK_CLIPBOARD` (1); one paste/attempt: `input [-d <id>] keyevent 279` (or `paste=true` only if bound to `d`; unverified: UI paste on `Empty`).
        // 2. Pre-installed authorized helper/IME (unverified).
        val (text, inject) = `Select ASCII input or authorized non-ASCII bridge`(d, goal) ?: return

        // Reuse focus; filter `fallbackInputConnection` from `dumpsys input_method` (`mServedView=null` precedes real `mServedInputConnection`).
        // `exit_code==0` / `mInputShown=true` != focus/landed text; missing connection != IME hang.
        // Clear only confirmed stale query (clear btn or `keycombination 113 29` + `keyevent 67`, never user draft) & verify empty+focused.
        // Legible readback vs `text`; retry once only on unfocused or confirmed `Empty` (not lag) with a concrete fix; never re-inject on Partial/Unreadable.
        if (!`Focus, clear stale query, inject, and read back <=2 attempts`(d, text, inject)) return

        // Plain entry stops here (`keyevent 66` can send in chat/forms); submit/send/publish/order needs separate auth + recheck.
        if (goal.isReadOnlySearch) { d.`submit search`(); d.`verify results`(goal) }
        else if (goal.requiresExternalSubmit && `Authorized to submit/send`()) { d.`recheck target & text`(text); d.`submit`() }
    }
}
```
