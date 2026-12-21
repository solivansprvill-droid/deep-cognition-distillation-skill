"""Local, append-only decision journal. Python 3.9+ standard library."""
import argparse
import json
import os
import re
import sqlite3
import sys
from contextlib import closing
from datetime import date
from pathlib import Path

BASE = {"id", "as_of", "claim", "evidence", "assumptions", "indicator",
        "invalidate_if", "action", "review_on"}
REVIEW = BASE | {"previous_revision", "outcome", "reason"}
OUTCOMES = ("supported", "refuted", "mixed", "pending")
ROOT = Path(__file__).resolve().parents[1]


def parse_date(value):
    result = date.fromisoformat(value)
    if result.isoformat() != value:
        raise ValueError("use YYYY-MM-DD")
    return result


def unique_fields(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("duplicate JSON field")
    return data


def validate(record, review):
    expected = REVIEW if review else BASE
    if not isinstance(record, dict) or set(record) != expected:
        raise ValueError("expected exactly these fields: " + ", ".join(sorted(expected)))
    for key, value in record.items():
        if key == "previous_revision":
            if type(value) is not int or value < 1:
                raise ValueError("invalid previous_revision")
        elif review and key == "review_on" and value is None:
            continue
        elif not isinstance(value, str) or not value.strip():
            raise ValueError("expected non-empty text for " + key)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", record["id"]):
        raise ValueError("invalid id")
    as_of = parse_date(record["as_of"])
    if record["review_on"] is not None and parse_date(record["review_on"]) <= as_of:
        raise ValueError("review_on must follow as_of")
    if review and record["outcome"] not in OUTCOMES:
        raise ValueError("invalid outcome")


def connect(path, create):
    path = path.expanduser().resolve()
    if ROOT in path.parents or path == ROOT:
        raise ValueError("keep the journal outside the skill directory")
    if create:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    return sqlite3.connect(path.as_uri() + ("?mode=rwc" if create else "?mode=rw"),
                           uri=True, isolation_level=None)


def append(db, record, review):
    with db:
        db.execute("BEGIN IMMEDIATE")
        if not review:
            db.execute("""CREATE TABLE IF NOT EXISTS decisions (
                topic TEXT NOT NULL, revision INTEGER NOT NULL, body TEXT NOT NULL,
                PRIMARY KEY(topic, revision))""")
        item = db.execute("""SELECT revision, body FROM decisions WHERE topic=?
                             ORDER BY revision DESC LIMIT 1""", (record["id"],)).fetchone()
        if review:
            if not item or record["previous_revision"] != item[0]:
                raise ValueError("unknown id or stale revision, run history first")
            if record["as_of"] < json.loads(item[1])["as_of"]:
                raise ValueError("review predates last entry")
        elif item:
            raise ValueError("id exists, use review")
        revision = item[0] + 1 if item else 1
        db.execute("INSERT INTO decisions VALUES (?, ?, ?)",
                   (record["id"], revision, json.dumps(record, ensure_ascii=False)))
    return {"id": record["id"], "revision": revision}


def read(db, topic=None, until=None):
    if topic is not None:
        rows = db.execute("SELECT revision, body FROM decisions WHERE topic=? ORDER BY revision",
                          (topic,))
    else:
        rows = db.execute("""SELECT revision, body FROM decisions JOIN
                            (SELECT topic, MAX(revision) AS revision FROM decisions GROUP BY topic)
                            USING (topic, revision)""")
    results = [dict(json.loads(body), revision=rev) for rev, body in rows]
    if topic is not None:
        if not results:
            raise ValueError("unknown id")
        return results
    return sorted((r for r in results if r["review_on"] and r["review_on"] <= until),
                  key=lambda r: (r["review_on"], r["id"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path.home() / ".dcd" / "journal.sqlite3")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("add", "review"):
        sub.add_parser(name).add_argument("file", help="JSON file or - for stdin")
    sub.add_parser("history").add_argument("id")
    sub.add_parser("due").add_argument("--on", default=date.today().isoformat())
    args = parser.parse_args()
    writing = args.command in ("add", "review")
    if writing:
        raw = sys.stdin.read() if args.file == "-" else Path(args.file).read_text(encoding="utf-8")
        record = json.loads(raw, object_pairs_hook=unique_fields)
        validate(record, args.command == "review")
    with closing(connect(args.db, args.command == "add")) as db:
        if writing:
            result = append(db, record, args.command == "review")
        elif args.command == "history":
            result = read(db, topic=args.id)
        else:
            result = read(db, until=parse_date(args.on).isoformat())
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if os.name == "posix":
        os.umask(0o077)
    try:
        main()
    except (ValueError, OSError, sqlite3.Error) as error:
        sys.exit(f"journal: {error}")
