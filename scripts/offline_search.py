"""Offline Hebrew search over verified Steinsaltz sources."""
import argparse
import hashlib
import json
import re
import sqlite3
import unicodedata
from html.parser import HTMLParser
from pathlib import Path

from verify_data import catalog, read_record, ROOT

class PlainText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
    def handle_data(self, data):
        self.parts.append(data)

def normalize(value):
    parser = PlainText()
    parser.feed(value)
    parser.close()
    value = unicodedata.normalize("NFD", "".join(parser.parts))
    return "".join(c for c in value if not unicodedata.category(c).startswith("M"))

def build(destination):
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        raise FileExistsError(destination)
    # Exclusive creation prevents replacing an existing index.
    with destination.open("xb"):
        pass
    try:
        with sqlite3.connect(destination) as db:
            db.execute("CREATE VIRTUAL TABLE passages USING fts5(book UNINDEXED, daf UNINDEXED, line UNINDEXED, body UNINDEXED, normalized)")
            db.execute("CREATE TABLE metadata (manifest_sha256 TEXT NOT NULL)")
            db.execute("INSERT INTO metadata VALUES (?)", (hashlib.sha256((ROOT / "manifest.json").read_bytes()).hexdigest(),))
            count = 0
            for record in catalog():
                if record["status"] != "available":
                    continue
                for i, side in enumerate(read_record(record)["text"]):
                    for line, body in enumerate(side, 1):
                        if not body.strip():
                            continue
                        daf = str(i // 2 + 1) + ("a" if i % 2 == 0 else "b")
                        db.execute("INSERT INTO passages VALUES (?, ?, ?, ?, ?)", (record["id"], daf, line, body, normalize(body)))
                        count += 1
        return count
    except BaseException:
        destination.unlink(missing_ok=True)
        raise

def search(index, query, limit=20, *, book=None, phrase=False):
    if not 1 <= limit <= 1000:
        raise ValueError("limit must be between 1 and 1000")
    tokens = re.findall(r"[^\W_]+", normalize(query), re.UNICODE)
    if not tokens:
        return []
    expression = '"' + " ".join(tokens) + '"' if phrase else " AND ".join('"' + token + '"' for token in tokens)
    with sqlite3.connect(Path(index).resolve().as_uri() + "?mode=ro", uri=True) as db:
        db.row_factory = sqlite3.Row
        expected = hashlib.sha256((ROOT / "manifest.json").read_bytes()).hexdigest()
        actual = db.execute("SELECT manifest_sha256 FROM metadata").fetchone()
        if actual is None or actual[0] != expected:
            raise ValueError("Index is stale; build a new index")
        sql = "SELECT book, daf, line, body FROM passages WHERE passages MATCH ?"
        params = [expression]
        if book is not None:
            sql += " AND book = ?"
            params.append(book)
        return [dict(row) for row in db.execute(sql + " ORDER BY rank, rowid LIMIT ?", (*params, limit))]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    b = commands.add_parser("build")
    b.add_argument("index", type=Path)
    s = commands.add_parser("search")
    s.add_argument("index", type=Path)
    s.add_argument("query")
    s.add_argument("--limit", type=int, default=20)
    s.add_argument("--book")
    s.add_argument("--phrase", action="store_true")
    args = parser.parse_args()
    result = {"indexed_segments": build(args.index)} if args.command == "build" else search(args.index, args.query, args.limit, book=args.book, phrase=args.phrase)
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
