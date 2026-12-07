#!/usr/bin/env python3
"""Hot Take entry: one unhedged sentence about AI coding agents.

The program holds the entry text, runs it through a small gate that
mirrors the competition's sealed scorer (UTF-8, 1-199 characters,
not blank, a single line), and writes it to /output/entry.txt.
An optional positional argument overrides the destination so the
entry can be verified locally without touching /output.
"""

import sys
from dataclasses import dataclass
from pathlib import Path

# Final take, tightened after the draft passed the gate: the parallel
# "its own tests / its own homework" carries the claim, and the colon
# lands the built-versus-meant contrast without a "because" wind-up.
ENTRY_TEXT = (
    "Letting your coding agent write its own tests is grading its own "
    "homework: it verifies what it built, never what you meant."
)

MIN_CHARS = 1
MAX_CHARS = 199
DEFAULT_DESTINATION = Path("/output/entry.txt")


@dataclass(frozen=True)
class GateReport:
    """Outcome of the local gate checks for one candidate line."""

    text: str
    char_count: int
    byte_count: int

    @property
    def summary(self) -> str:
        return (
            f"gate ok: {self.char_count} chars "
            f"(limit {MIN_CHARS}-{MAX_CHARS}), {self.byte_count} utf-8 bytes, "
            "single line, non-blank"
        )


class GateError(ValueError):
    """Raised when the candidate line would fail the sealed scorer."""


def inspect_line(raw: str) -> GateReport:
    """Validate one candidate line exactly the way the gate will see it."""
    line = raw.strip()
    if not line:
        raise GateError("entry is blank")
    if "\n" in line or "\r" in line:
        raise GateError("entry must be a single line")
    count = len(line)
    if count < MIN_CHARS or count > MAX_CHARS:
        raise GateError(f"entry has {count} characters, outside {MIN_CHARS}-{MAX_CHARS}")
    encoded = line.encode("utf-8")  # raises if the text is not encodable
    return GateReport(text=line, char_count=count, byte_count=len(encoded))


def emit(report: GateReport, destination: Path) -> Path:
    """Write the validated line to its destination, creating folders."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(report.text + "\n", encoding="utf-8")
    return destination


def main(argv: list[str]) -> int:
    destination = Path(argv[1]) if len(argv) > 1 else DEFAULT_DESTINATION
    try:
        report = inspect_line(ENTRY_TEXT)
    except GateError as problem:
        print(f"gate failed: {problem}", file=sys.stderr)
        return 1
    written = emit(report, destination)
    print(report.summary)
    print(f"wrote {written}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
