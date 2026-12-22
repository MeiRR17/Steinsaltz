"""Structural adapter only; does not authorize or import any edition."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Passage:
    chapter: int
    halakhah: int
    line: int
    body: str

def iter_passages(document):
    if document.get("sectionNames") != ["Chapter", "Halakhah", "Line"]:
        raise ValueError("Unsupported section schema")
    if document.get("language") != "he":
        raise ValueError("Expected Hebrew")
    chapters = document.get("text")
    if not isinstance(chapters, list):
        raise ValueError("Expected chapter array")
    for chapter, halakhot in enumerate(chapters, 1):
        if not isinstance(halakhot, list):
            raise ValueError("Expected halakhah array")
        for halakhah, lines in enumerate(halakhot, 1):
            if not isinstance(lines, list):
                raise ValueError("Expected line array")
            for line, body in enumerate(lines, 1):
                if not isinstance(body, str):
                    raise ValueError("Expected text string")
                if body.strip():
                    yield Passage(chapter, halakhah, line, body)
