"""Run the real one-shot watcher against temporary boards, never a live queue."""

import json
import os
import signal
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from queue import Queue
from threading import Thread

SCRIPT = Path(__file__).resolve().with_name("watch_discussion.py")
TIMEOUT = 6


class DiscussionWatchTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.board = Path(tmp.name).resolve() / "测试 kanban"
        self.folder = self.board / "discussion"
        self.folder.mkdir(parents=True)
        self.cmd = [sys.executable, "-B", "-u", str(SCRIPT), "."]

    def arm(self, count=0):
        proc = subprocess.Popen(
            self.cmd,
            cwd=self.board,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            encoding="utf-8",
        )
        self.addCleanup(proc.stderr.close)
        self.addCleanup(proc.stdout.close)
        self.addCleanup(proc.wait, timeout=TIMEOUT)
        self.addCleanup(proc.kill)
        # select() cannot wait on subprocess pipes on Windows.
        header = Queue()
        Thread(target=lambda: header.put(proc.stdout.readline()), daemon=True).start()
        record = header.get(timeout=TIMEOUT).strip()
        self.assertEqual(record, f"ARMED {self.folder} {count}")
        return proc

    def ready(self, proc, name):
        out, err = proc.communicate(timeout=TIMEOUT)
        self.assertEqual(proc.returncode, 0, err)
        self.assertTrue(out.startswith("READY "), out)
        self.assertEqual(json.loads(out[6:]), [name])

    def test_empty_then_filled_and_rearm(self):
        card = self.folder / "一张新卡.md"
        card.touch()
        proc = self.arm()
        card.write_text("content")
        self.ready(proc, card.name)
        proc = self.arm(1)
        new = self.folder / "second.md"
        new.touch()
        with self.assertRaises(subprocess.TimeoutExpired):
            proc.wait(timeout=0.2)
        new.write_text("filled")
        self.ready(proc, new.name)

    def test_only_arrivals_not_edits_or_non_cards(self):
        old = self.folder / "existing.md"
        old.write_text("old")
        proc = self.arm(1)
        for name in ("Draft.md", "YYYY-MM-DD-title.md", ".hidden.md", "other.txt"):
            (self.folder / name).write_text("ignore")
        (self.folder / "directory.md").mkdir()
        if os.name != "nt":
            (self.folder / "link.md").symlink_to(old)
        old.write_text("")
        with self.assertRaises(subprocess.TimeoutExpired):
            proc.wait(timeout=0.2)
        old.write_text("edit")
        staged = self.board / "staged"
        staged.write_text("replacement")
        staged.replace(old)
        with self.assertRaises(subprocess.TimeoutExpired):
            proc.wait(timeout=0.2)
        staged.write_text("new")
        staged.rename(self.folder / "arrived.md")
        self.ready(proc, "arrived.md")

    def test_lock_released_on_termination(self):
        if os.name == "posix":
            mask = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM})
            try:
                proc = self.arm()
            finally:
                signal.pthread_sigmask(signal.SIG_SETMASK, mask)
        else:
            proc = self.arm()
        other = subprocess.run(
            self.cmd, cwd=self.board, capture_output=True, timeout=TIMEOUT, check=False
        )
        self.assertNotEqual(other.returncode, 0)
        self.assertNotIn(b"ARMED", other.stdout)
        self.assertIn(b"BlockingIOError", other.stderr)
        proc.terminate()
        proc.wait(timeout=TIMEOUT)
        proc = self.arm()
        (self.folder / "new.md").write_text("ready")
        self.ready(proc, "new.md")
        self.assertEqual(list(self.board.iterdir()), [self.folder])
        self.assertEqual(list(self.folder.iterdir()), [self.folder / "new.md"])

    def test_directory_loss_is_not_a_card(self):
        proc = self.arm()
        self.folder.rename(self.board / "previous")
        self.folder.mkdir()
        (self.folder / "wrong.md").write_text("other board")
        out, _ = proc.communicate(timeout=TIMEOUT)
        self.assertNotEqual(proc.returncode, 0)
        self.assertNotIn("READY", out)


if __name__ == "__main__":
    unittest.main()
