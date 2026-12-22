"""Canonical coordinate adapters; independent of source licensing."""
from yerushalmi_schema import iter_passages

def bavli_rows(book, text):
    for i, side in enumerate(text):
        for line, body in enumerate(side, 1):
            if body.strip():
                yield {"book": book, "daf": str(i // 2 + 1) + ("a" if i % 2 == 0 else "b"), "line": line, "body": body}

def yerushalmi_rows(book, document):
    for passage in iter_passages(document):
        yield {"book": book, "chapter": passage.chapter, "halakhah": passage.halakhah, "line": passage.line, "body": passage.body}
