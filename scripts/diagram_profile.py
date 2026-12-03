#!/usr/bin/env python3
"""Write the diagram-design profile `jungle-deck` and its project marker.

vendor/diagram-design takes its colors and fonts from a style guide. A
profile in ~/.diagram-design/profiles/ is a full style guide that replaces
the shipped one, and a `.diagram-design` file in the project root selects
it (vendor/diagram-design/references/profiles.md). This script makes the
profile from the vendored style guide. Every color and font becomes a deck
token (`var(--paper)`, `var(--font-body)`, ...), so a figure takes the
colors of the deck it sits in. ADR 0002 records why.

    diagram_profile.py --marker <save folder>

Writes ~/.diagram-design/profiles/jungle-deck.md when it is missing or its
body changed, and <save folder>/.diagram-design when it is missing. Prints
one line per file.

Exit 0: both files are in place. Exit 1: the save folder has a different
`.diagram-design`; nothing was replaced. Exit 2: the vendored style guide
changed shape; the message names the table, and ROLES or FAMILIES below
need a value for it.
"""

import argparse
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STYLE_GUIDE = ROOT / "vendor" / "diagram-design" / "references" / "style-guide.md"
SLUG = "jungle-deck"
MARKER = f"profile: {SLUG}\n"

NODE_FILL = "color-mix(in srgb, var(--ink) 12%, var(--paper))"
# Semantic role -> deck token. One value for the light and the dark column:
# the deck has one skin, and its :root holds the real values.
ROLES = {
    "paper": "var(--paper)",
    "paper-2": NODE_FILL,
    "ink": "var(--ink)",
    "ink-strong": "var(--ink)",
    "muted": "var(--mut)",
    "soft": "var(--mut)",
    "rule": "var(--grid)",
    "rule-solid": "var(--grid)",
    "accent": "var(--acc)",
    "accent-tint": "color-mix(in srgb, var(--acc) 18%, var(--paper))",
    "link": "var(--mut)",
}
# Typography role -> deck font token.
FAMILIES = {
    "title": "var(--font-body)",
    "node-name": "var(--font-body)",
    "callout": "var(--font-body)",
    "sublabel": "var(--font-mono)",
    "eyebrow": "var(--font-mono)",
    "arrow-label": "var(--font-mono)",
}
NOTE = (
    "> **jungle-deck profile.** Every color and font below is a deck token,"
    " written as `var(--…)` or `color-mix()`. The `:root` of the deck sets"
    " the values, so one profile serves every deck. Measure contrast with the"
    " deck's real `:root` values (jungle-deck `reference/build.md`, Figures).\n"
)
HEADER_RE = re.compile(r"\A<!-- diagram-design-profile\n(.*?)\n-->\n", re.S)
HEX_CELL_RE = re.compile(r"`#[0-9a-fA-F]{3,8}`(?: \([^)]*\))?")


class ShapeError(Exception):
    """The vendored style guide no longer has the shape this script maps."""


def section_span(text, heading):
    """(start, end) of the body under `heading`, up to the next heading of any level."""
    m = re.search(rf"^{re.escape(heading)}\s*$", text, re.M)
    if not m:
        raise ShapeError(f"missing section: {heading}")
    end = re.compile(r"^#+ ", re.M).search(text, m.end())
    return m.end(), end.start() if end else len(text)

def map_rows(text, heading, table, columns):
    """Set `columns` of every `| \\`key\\` |` row under `heading` from `table`."""
    start, end = section_span(text, heading)
    seen, out = set(), []
    for line in text[start:end].split("\n"):
        m = re.match(r"\| `([a-z0-9-]+)` \|", line)
        if m:
            key = m.group(1)
            if key not in table:
                raise ShapeError(f"{heading}: no deck value for `{key}`")
            cells = line.split("|")
            for c in columns:
                cells[c] = f" `{table[key]}` "
            line = "|".join(cells)
            seen.add(key)
        out.append(line)
    missing = sorted(set(table) - seen)
    if missing:
        raise ShapeError(f"{heading}: rows gone: {', '.join(missing)}")
    return text[:start] + "\n".join(out) + text[end:]


def build_body(style_guide):
    """The profile body: the style guide with deck tokens in place of its values."""
    text = map_rows(style_guide, "### Semantic roles", ROLES, (3, 4))
    try:
        start, end = section_span(text, "### Series palette (multi-series chart types only)")
        series = re.sub(r"(?m)^(\| `series-\d+` \|)[^|]*\|[^|]*\|",
                        r"\1 `var(--mut)` | `var(--mut)` |", text[start:end])
        text = text[:start] + series + text[end:]
    except ShapeError:
        pass  # the series palette is optional for a profile
    text = map_rows(text, "## Typography", FAMILIES, (2,))
    text, n = re.subn(r"(?m)^Font source: `web`$", "Font source: `system`", text)
    if n != 1:
        raise ShapeError("### Font source: no line `Font source: `web``")
    start, end = section_span(text, "## Node type → treatment")
    text = text[:start] + HEX_CELL_RE.sub(f"`{NODE_FILL}`", text[start:end]) + text[end:]
    title = text.index("\n", text.index("# Style Guide")) + 1
    return text[:title] + "\n" + NOTE + text[title:]


def header(created, today):
    return ("<!-- diagram-design-profile\n"
            f"name: jungle-deck\nslug: {SLUG}\nsource-url: none\n"
            f"created: {created}\nupdated: {today}\n"
            "notes: Written by jungle-deck scripts/diagram_profile.py from the vendored style guide\n"
            "-->\n")


def write_profile(profiles, style_guide=STYLE_GUIDE, today=None):
    """Write <profiles>/jungle-deck.md when it is missing or its body changed. Returns the status line."""
    today = today or date.today().isoformat()
    body = build_body(style_guide.read_text(encoding="utf-8"))
    path = profiles / f"{SLUG}.md"
    created = today
    if path.exists():
        old = path.read_text(encoding="utf-8")
        m = HEADER_RE.match(old)
        if m:
            if old[m.end():] == body:
                return f"profile: unchanged {path}"
            c = re.search(r"(?m)^created: (\d{4}-\d{2}-\d{2})$", m.group(1))
            created = c.group(1) if c else today
    profiles.mkdir(parents=True, exist_ok=True)
    path.write_text(header(created, today) + body, encoding="utf-8")
    return f"profile: wrote {path}"


def write_marker(save_folder):
    """(exit code, status line). Never replaces a marker that selects another profile."""
    path = save_folder / ".diagram-design"
    if path.exists():
        old = path.read_text(encoding="utf-8")
        if old.strip() == MARKER.strip():
            return 0, f"marker: unchanged {path}"
        return 1, f"marker: {path} holds {old.strip()!r}, not {MARKER.strip()!r}. Not replaced"
    path.write_text(MARKER, encoding="utf-8")
    return 0, f"marker: wrote {path}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--marker", type=Path, required=True, metavar="SAVE_FOLDER",
                    help="the save folder of the presentation, diagram-design's project root")
    args = ap.parse_args(argv)
    try:
        print(write_profile(Path.home() / ".diagram-design" / "profiles"))
    except ShapeError as e:
        print(f"error: {STYLE_GUIDE} changed shape: {e}", file=sys.stderr)
        return 2
    code, line = write_marker(args.marker)
    print(line)
    return code


if __name__ == "__main__":
    sys.exit(main())
