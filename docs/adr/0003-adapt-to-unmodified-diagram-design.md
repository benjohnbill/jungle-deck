# Adapt jungle-deck to an unmodified diagram-design

Decided 2026-12-03 by the author, in a grilling session. Supersedes the
vendored-fork approach of 2026-10-29.

`vendor/diagram-design/` is a byte-identical copy of the whole upstream
`skills/diagram-design/` folder. jungle-deck adapts to it from outside: the
slide as a whole belongs to jungle-deck, the diagram belongs to upstream.
The upstream copy tracks upstream, so a monthly update is a folder
replacement and not a hand merge.

- **Style.** A diagram-design profile `jungle-deck` in
  `~/.diagram-design/profiles/` maps every semantic role and font to a deck
  token (`var(--paper)`, `var(--font-body)`, ...). A `.diagram-design`
  marker in the save folder selects it. The marker passes upstream's
  style-guide gate by upstream's own rule, and a figure takes the colors of
  the deck it sits in. `scripts/diagram_profile.py` writes both files from
  the vendored style guide.
- **Output.** diagram-design writes its usual single HTML file, one per
  figure, in `<save folder>/figures/`. Upstream checks run on that file.
  `scripts/export_svg.py --system-fonts` turns it into an inline-safe SVG
  (scoped CSS, prefixed ids, `data-step` kept), and build puts that SVG into
  the slot.
- **Slide rules stay in jungle-deck** (`reference/build.md` § Figures):
  select by the `Show` line, the slot size, projector contrast and type
  floors, `data-step` reveals, and `<python_cmd>`. Diagram grammar
  (flowchart chips, brackets, legends, spacing) is upstream's. A gap found
  in a real talk goes upstream as an issue, not into the copy.
- **Python 3.9 or later.** Upstream scripts use `tuple[...]` at module level
  and `str.removeprefix`. Keeping 3.8 would mean edited files again.

## Considered Options

- **Edited partial copy (2026-10-29 to 2026-12-03).** Seven types, and a
  "Slide-scale overrides" section in place of the style-guide gate. Every
  upstream update needed a hand merge, and upstream moved
  `verify-geometry.py` into the skill folder, so the path list broke.
- **Students install the diagram-design plugin.** No copy to keep. Rejected:
  one more install step, and each student runs a version jungle-deck never
  tested.
- **A customized `style-guide.md` in the copy, or a profile header on it.**
  Rejected: either one is an edited file again.
- **A marker at the git repo root.** Rejected: it can land in a team
  repository. The save folder is jungle-deck's own space.

## Consequences

- The copy is 6.6 MB and about 340 files, most of them examples.
- `~/.diagram-design/profiles/jungle-deck.md` is written outside the skill.
  The student's other profiles are never touched, and a marker that selects
  another profile is never replaced without asking.
- A profile holds `var(--…)` and no hex values, so it cannot measure
  contrast. Build measures it against the deck's real `:root` values.
