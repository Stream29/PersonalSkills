"""Wake once on a new nonempty Discussion card. No board writes or polling."""

import ctypes
import json
import os
import select
import signal
import stat
import sys
from contextlib import ExitStack
from pathlib import Path


def open_fd(scope, path, flags):
    fd = os.open(path, flags)
    scope.callback(os.close, fd)
    return fd


def macos_events(scope, directory):
    queue = select.kqueue()
    scope.callback(queue.close)
    lost = select.KQ_NOTE_DELETE | select.KQ_NOTE_RENAME | select.KQ_NOTE_REVOKE

    def subscribe(fd):
        event = select.kevent(
            fd,
            filter=select.KQ_FILTER_VNODE,
            flags=select.KQ_EV_ADD | select.KQ_EV_CLEAR,
            fflags=select.KQ_NOTE_WRITE | select.KQ_NOTE_EXTEND | lost,
        )
        queue.control([event], 0)

    def track_empty(path, placeholders):
        # Directory events alone miss appends to an existing empty file on macOS.
        fd = open_fd(placeholders, path, os.O_EVTONLY | os.O_NOFOLLOW)
        subscribe(fd)
        return os.fstat(fd).st_size  # A writer may have beaten registration.

    def wait():
        (event,) = queue.control([], 1)
        if event.ident == directory and event.fflags & lost:
            raise RuntimeError("Discussion directory lost")

    subscribe(directory)
    return wait, track_empty


def linux_events(scope, folder):
    libc = ctypes.CDLL(None, use_errno=True)
    fd = libc.inotify_init1(os.O_CLOEXEC)
    if fd < 0:
        raise OSError(ctypes.get_errno(), "inotify_init1")
    scope.callback(os.close, fd)
    # Also watch the parent: the open directory lock can delay IN_DELETE_SELF.
    moved_from, moved_to, create, delete = 0x40, 0x80, 0x100, 0x200
    modify, close_write, delete_self, move_self = 0x02, 0x08, 0x400, 0x800
    names = moved_from | moved_to | create | delete
    events = names | modify | close_write | delete_self | move_self
    for path, mask in ((folder.parent, moved_from | delete), (folder, events)):
        if libc.inotify_add_watch(fd, os.fsencode(path), mask) < 0:
            raise OSError(ctypes.get_errno(), "inotify_add_watch", path)
    # Events (including overflows) are only hints. Re-read the authoritative directory.
    return lambda: os.read(fd, 65536), None


def windows_events(scope, folder, identity):
    from ctypes import wintypes as w

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)

    def api(name, result, *args):
        fn = getattr(kernel, name)
        fn.argtypes, fn.restype = args, result
        return fn

    create_mutex = api("CreateMutexW", w.HANDLE, w.LPVOID, w.BOOL, w.LPCWSTR)
    first = api("FindFirstChangeNotificationW", w.HANDLE, w.LPCWSTR, w.BOOL, w.DWORD)
    advance = api("FindNextChangeNotification", w.BOOL, w.HANDLE)
    wait_many = api(
        "WaitForMultipleObjects",
        w.DWORD,
        w.DWORD,
        ctypes.POINTER(w.HANDLE),
        w.BOOL,
        w.DWORD,
    )

    # The lifetime of this named handle, not a lock file, excludes a second watcher.
    name = rf"Global\KanbanDiscussion-{identity.st_dev:x}-{identity.st_ino:x}"
    ctypes.set_last_error(0)
    mutex = create_mutex(None, False, name)
    error = ctypes.get_last_error()
    if not mutex:
        raise ctypes.WinError(error)
    scope.callback(api("CloseHandle", w.BOOL, w.HANDLE), mutex)
    if error == 183:  # ERROR_ALREADY_EXISTS
        raise BlockingIOError("Discussion watcher already running")

    handles = (w.HANDLE * 2)()
    file_name, dir_name, size, last_write = 1, 2, 8, 16
    watches = ((folder.parent, dir_name), (folder, file_name | size | last_write))
    for i, (path, mask) in enumerate(watches):
        handle = first(str(path), False, mask)
        if handle == w.HANDLE(-1).value:
            raise ctypes.WinError(ctypes.get_last_error())
        scope.callback(api("FindCloseChangeNotification", w.BOOL, w.HANDLE), handle)
        handles[i] = handle

    def wait():
        i = wait_many(len(handles), handles, False, 0xFFFFFFFF)  # INFINITE
        # Rearm before the next snapshot.
        if i >= len(handles) or not advance(handles[i]):
            raise ctypes.WinError(ctypes.get_last_error())

    return wait, None


def subscribe(scope, folder, identity):
    if sys.platform == "win32":
        return windows_events(scope, folder, identity)
    if sys.platform not in ("darwin", "linux"):
        raise RuntimeError(f"No native Discussion watcher on {sys.platform}")

    import fcntl

    directory = open_fd(scope, folder, os.O_RDONLY | os.O_DIRECTORY)
    fcntl.flock(directory, fcntl.LOCK_EX | fcntl.LOCK_NB)
    if sys.platform == "darwin":
        return macos_events(scope, directory)
    return linux_events(scope, folder)


def watch(folder):
    identity = folder.stat()
    with ExitStack() as scope:
        wait, track_empty = subscribe(scope, folder, identity)
        known = None
        while True:
            with ExitStack() as placeholders:
                ready = set()
                for path in folder.iterdir():
                    name = path.name
                    if (
                        path.suffix != ".md"
                        or name.startswith(".")
                        or name in {"Draft.md", "YYYY-MM-DD-title.md"}
                    ):
                        continue
                    try:
                        info = path.lstat()
                        if not stat.S_ISREG(info.st_mode):
                            continue
                        # Truncating and rewriting a known card is not a new arrival.
                        if (
                            info.st_size
                            or (known is not None and name in known)
                            or (track_empty and track_empty(path, placeholders))
                        ):
                            ready.add(name)
                    except FileNotFoundError:
                        continue  # Concurrent move; the directory watch stays registered.
                if not os.path.samestat(identity, folder.stat()):
                    raise RuntimeError(f"Discussion directory replaced: {folder}")
                if known is None:
                    print("ARMED", folder, len(ready), flush=True)
                elif added := ready - known:
                    names = json.dumps(sorted(added), ensure_ascii=False)
                    print("READY", names, flush=True)
                    return
                known = ready
                wait()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: watch_discussion.py BOARD")
    if os.name == "posix":
        # A PTY launcher can pass a blocked signal mask through exec. Stopping must release the lock.
        stops = {signal.SIGHUP, signal.SIGINT, signal.SIGTERM}
        signal.pthread_sigmask(signal.SIG_UNBLOCK, stops)
    sys.stdout.reconfigure(encoding="utf-8")
    watch(Path(sys.argv[1]).resolve() / "discussion")
