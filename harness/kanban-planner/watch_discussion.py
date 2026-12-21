"""One macOS Discussion arrival per terminal. No queue actions or schedule polling."""
import fcntl
import json
import os
from pathlib import Path
import select
import stat
import sys
from contextlib import ExitStack


LOST = select.KQ_NOTE_DELETE | select.KQ_NOTE_RENAME | select.KQ_NOTE_REVOKE


def subscribe(queue, fd):
    event = select.kevent(fd, filter=select.KQ_FILTER_VNODE,
                          flags=select.KQ_EV_ADD | select.KQ_EV_CLEAR,
                          fflags=select.KQ_NOTE_WRITE | select.KQ_NOTE_EXTEND | LOST)
    queue.control([event], 0)


def watch(folder):
    with ExitStack() as scope:
        directory = os.open(folder, os.O_RDONLY | os.O_DIRECTORY)
        scope.callback(os.close, directory)
        fcntl.flock(directory, fcntl.LOCK_EX | fcntl.LOCK_NB)
        queue = select.kqueue()
        scope.callback(queue.close)
        subscribe(queue, directory)
        known = None
        while True:
            with ExitStack() as placeholders:
                ready = set()
                for path in folder.iterdir():
                    name = path.name
                    if path.suffix != ".md" or name.startswith(".") or name in {"Draft.md", "YYYY-MM-DD-title.md"}:
                        continue
                    try:
                        info = path.lstat()
                        if not stat.S_ISREG(info.st_mode):
                            continue
                        if not info.st_size:
                            # In-place writes do not necessarily notify the parent directory.
                            fd = os.open(path, os.O_EVTONLY | os.O_NOFOLLOW)
                            placeholders.callback(os.close, fd)
                            subscribe(queue, fd)
                            info = os.fstat(fd)  # A writer may have beaten registration.
                        if info.st_size:
                            ready.add(name)
                    except FileNotFoundError:
                        continue  # Concurrent move; the directory watch stays registered.
                if known is None:
                    print("ARMED", folder, len(ready), flush=True)
                elif added := ready - known:
                    print("READY", json.dumps(sorted(added), ensure_ascii=False), flush=True)
                    return
                known = ready
                event, = queue.control([], 1)
                if event.ident == directory and event.fflags & LOST:
                    raise RuntimeError(f"Discussion directory replaced: {folder}")


if __name__ == "__main__":
    watch(Path(sys.argv[1]).resolve() / "discussion")
