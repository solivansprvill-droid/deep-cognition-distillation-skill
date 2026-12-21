"""CLI regression tests, isolated from the user's actual journal."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "journal.py"


def fixture(name):
    return json.loads((ROOT / "examples" / name).read_text(encoding="utf-8"))


class JournalTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = Path(folder.name) / "private folder" / "测试.sqlite3"
        self.start = fixture("start.json")
        self.review = fixture("review.json")
        self.topic = self.start["id"]

    def cli(self, *args, data=None, fail=False):
        cmd = [sys.executable, str(SCRIPT), "--db", str(self.db), *args]
        if data is not None:
            cmd.append("-")
            if not isinstance(data, str):
                data = json.dumps(data)
        run = subprocess.run(cmd, input=data, capture_output=True, text=True, timeout=10)
        if fail:
            self.assertNotEqual(run.returncode, 0)
            self.assertIn("journal:", run.stderr)
            self.assertNotIn("Traceback", run.stderr)
            return
        self.assertEqual(run.returncode, 0, run.stderr)
        return json.loads(run.stdout)

    def test_append_and_retrieve(self):
        self.cli("add", str(ROOT / "examples/start.json"))
        self.cli("review", data=self.review)
        self.assertEqual(self.cli("history", self.topic),
                         [dict(self.start, revision=1), dict(self.review, revision=2)])

    def test_due_inclusive_only_latest(self):
        self.cli("add", data=self.start)
        self.assertEqual(self.cli("due", "--on", "2026-11-14"), [])
        self.assertEqual(len(self.cli("due", "--on", "2026-11-15")), 1)
        self.cli("review", data=self.review)
        self.assertEqual(self.cli("due", "--on", "2026-11-28"), [])
        self.assertEqual(self.cli("due", "--on", "2026-11-29")[0]["revision"], 2)

    def test_duplicate_and_stale_writes(self):
        self.cli("add", data=self.start)
        self.cli("add", data=self.start, fail=True)
        self.cli("review", data=self.review)
        self.cli("review", data=self.review, fail=True)
        self.assertEqual(len(self.cli("history", self.topic)), 2)

    def test_invalid_initial_data(self):
        for change in ({"id": "../bad"}, {"indicator": " "}, {"review_on": None},
                       {"extra": 4}, {"as_of": "2026-02-29"}, {"review_on": self.start["as_of"]}):
            with self.subTest(change=change):
                self.cli("add", data=dict(self.start, **change), fail=True)
        for bad in ('{', '[]', '{"id":"a","id":"b"}', '{}'):
            self.cli("add", data=bad, fail=True)
        self.assertFalse(self.db.exists())

    def test_invalid_revision_is_atomic(self):
        self.cli("add", data=self.start)
        for change in ({"previous_revision": True}, {"id": "other"}, {"outcome": "win"},
                       {"as_of": "2026-10-31"}, {"reason": ""}, {"previous_revision": 7}):
            self.cli("review", data=dict(self.review, **change), fail=True)
        self.assertEqual(self.cli("history", self.topic), [dict(self.start, revision=1)])

    def test_close_and_resume(self):
        self.cli("add", data=self.start)
        self.cli("review", data=dict(self.review, review_on=None))
        self.assertEqual(self.cli("due", "--on", "2027-01-01"), [])
        self.assertIsNone(self.cli("history", self.topic)[-1]["review_on"])
        self.cli("review", data=dict(self.review, previous_revision=2, outcome="pending"))
        self.assertEqual(self.cli("due", "--on", "2027-01-01")[0]["revision"], 3)

    def test_separate_topics_and_due_order(self):
        self.cli("add", data=self.start)
        self.cli("add", data=dict(self.start, id="second", review_on="2026-11-10"))
        self.assertEqual([r["id"] for r in self.cli("due", "--on", "2026-11-15")],
                         ["second", self.topic])
        self.cli("history", "unknown", fail=True)

    def test_read_does_not_initialize(self):
        self.cli("history", self.topic, fail=True)
        self.cli("due", fail=True)
        self.assertFalse(self.db.exists())

    def test_repo_storage_rejected(self):
        self.db = ROOT / "evals" / "never-create.sqlite3"
        self.cli("add", data=self.start, fail=True)
        self.assertFalse(self.db.exists())


if __name__ == "__main__":
    unittest.main()
