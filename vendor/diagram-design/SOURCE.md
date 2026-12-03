# Source

This folder is a copy of the `skills/diagram-design/` folder of
diagram-design by Cathryn Lavery, under the MIT License. `LICENSE` comes
from the repository root. No file is edited. Every file is byte-identical
to upstream.

- Upstream: https://github.com/cathrynlavery/diagram-design
- Version: 2.6.192, commit 8a6398c954b61fd98e0a7cfbd4f384ec10e1b7d6
  (2026-12-01, copied 2026-12-03)
- Edited files: none.

jungle-deck adapts to this copy from outside it (ADR 0003):

- `reference/build.md` § Figures holds the slide rules and the order of
  the steps.
- `scripts/diagram_profile.py` writes the profile `jungle-deck` from
  `references/style-guide.md`, and the `.diagram-design` marker in the
  save folder.

## To update

1. Replace the whole folder with `skills/diagram-design/` of a newer
   upstream commit, and copy `LICENSE` from the repository root. Edit
   nothing.
2. Run `python3 -m unittest discover -s tests`. A failure in
   `tests/test_vendor_diagram.py` names the part that changed: the scripts,
   the export contract, or the style guide shape that
   `scripts/diagram_profile.py` maps. Fix jungle-deck, not this copy.
3. Change the version above.
4. Run `python3 ~/dev/tools/dev_update/scripts/distill_check.py --bump jungle-deck-diagram-design`.
