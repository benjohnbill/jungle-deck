"""Contract checks for the vendored diagram-design copy (ADR 0002).

The copy is unmodified upstream, so these tests check what jungle-deck relies
on: the scripts run on this Python, the export keeps deck tokens and steps,
and scripts/diagram_profile.py can map the vendored style guide. A failure
after an upstream update names the part to fix in jungle-deck.

Run: python3 -m unittest discover -s tests
"""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VENDOR = ROOT / "vendor" / "diagram-design"
EXAMPLES = sorted((VENDOR / "assets").glob("example-*-dark.html"))
sys.path.insert(0, str(ROOT / "scripts"))
import diagram_profile as dp  # noqa: E402

# A working file as reference/build.md § Figures writes it: profile tokens in
# the SVG, deck preview values on `html`, one step group.
WORKING_FILE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<title>s3-fig</title>
<style>
  html { --paper: #0f0f0f; --ink: #e8e4df; --mut: #9a9a9a; --acc: #d4a574; --grid: #222222;
         --font-body: system-ui, sans-serif; --font-mono: ui-monospace, monospace; }
  body { font-family: var(--font-body); background: var(--paper); color: var(--ink); }
  svg { width: 100%; min-width: 1160px; display: block; }
</style>
</head>
<body>
<svg viewBox="0 0 1160 440" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="s3-fig-title s3-fig-desc">
  <title id="s3-fig-title">write 경로</title>
  <desc id="s3-fig-desc">시스템 콜 write가 sys_write로 가는 경로.</desc>
  <defs>
    <marker id="arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="var(--mut)"/></marker>
  </defs>
  <rect width="100%" height="100%" fill="var(--paper)"/>
  <g data-step="1">
    <rect x="100" y="180" width="200" height="64" rx="6" fill="color-mix(in srgb, var(--ink) 12%, var(--paper))" stroke="var(--acc)" stroke-width="3"/>
    <text x="200" y="217" text-anchor="middle" font-family="var(--font-mono)" font-size="16" font-weight="600" fill="var(--ink)">sys_write()</text>
  </g>
</svg>
</body>
</html>
"""


def run(script, *args):
    return subprocess.run([sys.executable, str(VENDOR / "scripts" / script), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8")


class VerifyScriptsTest(unittest.TestCase):
    def check(self, script):
        self.assertTrue(EXAMPLES)
        result = run(script, *EXAMPLES)
        self.assertEqual(result.returncode, 0, result.stdout[-2000:] + result.stderr[-2000:])

    def test_self_check_runs_on_this_python(self):
        self.check("self_check.py")

    def test_verify_geometry_runs_on_this_python(self):
        self.check("verify_geometry.py")


class ExportContractTest(unittest.TestCase):
    """build.md step 4: the inlined SVG takes the deck's colors and keeps its steps."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        src = Path(cls.tmp.name) / "s3-fig.html"
        src.write_text(WORKING_FILE, encoding="utf-8")
        cls.checks = [run("self_check.py", "--offline", src), run("verify_geometry.py", src)]
        out = Path(cls.tmp.name) / "s3-fig.svg"
        cls.export = run("export_svg.py", "--system-fonts", src, out)
        cls.svg = out.read_text(encoding="utf-8") if out.exists() else ""

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_working_file_passes_the_checks(self):
        for result in self.checks:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_export_keeps_deck_tokens_and_drops_preview_values(self):
        self.assertEqual(self.export.returncode, 0, self.export.stderr)
        self.assertIn('fill="var(--paper)"', self.svg)
        self.assertIn("color-mix(in srgb, var(--ink) 12%, var(--paper))", self.svg)
        # The html preview rule must not reach the deck: it would pin one theme.
        self.assertNotIn("#0f0f0f", self.svg)
        self.assertNotIn("googleapis", self.svg)

    def test_export_keeps_steps_and_prefixes_ids(self):
        self.assertIn('data-step="1"', self.svg)
        self.assertIn('id="s3-fig-root"', self.svg)
        self.assertIn('id="s3-fig-arrow"', self.svg)
        self.assertNotIn('id="arrow"', self.svg)


class ProfileTest(unittest.TestCase):
    """scripts/diagram_profile.py maps the vendored style guide to deck tokens."""

    @classmethod
    def setUpClass(cls):
        cls.body = dp.build_body(dp.STYLE_GUIDE.read_text(encoding="utf-8"))

    def section(self, heading):
        start, end = dp.section_span(self.body, heading)
        return self.body[start:end]

    def test_no_hex_value_left_in_roles_or_fonts(self):
        for heading in ("### Semantic roles", "## Typography"):
            rows = [l for l in self.section(heading).splitlines() if l.startswith("| `")]
            self.assertTrue(rows, heading)
            for row in rows:
                self.assertNotRegex(row, r"#[0-9a-fA-F]{3,8}\b", row)
                self.assertNotRegex(row, r"Geist|Instrument Serif", row)

    def test_fonts_need_no_network(self):
        self.assertRegex(self.body, r"(?m)^Font source: `system`$")

    def test_unmapped_role_fails_loudly(self):
        guide = dp.STYLE_GUIDE.read_text(encoding="utf-8").replace("| `link` |", "| `glow` | x | `#ffffff` | `#000000` |\n| `link` |", 1)
        with self.assertRaisesRegex(dp.ShapeError, "glow"):
            dp.build_body(guide)

    def test_profile_rewrites_only_on_change_and_keeps_created(self):
        with tempfile.TemporaryDirectory() as tmp:
            profiles = Path(tmp)
            self.assertIn("wrote", dp.write_profile(profiles, today="2026-12-01"))
            self.assertIn("unchanged", dp.write_profile(profiles, today="2026-12-02"))
            path = profiles / "jungle-deck.md"
            path.write_text(path.read_text(encoding="utf-8") + "stale\n", encoding="utf-8")
            self.assertIn("wrote", dp.write_profile(profiles, today="2026-12-03"))
            text = path.read_text(encoding="utf-8")
            self.assertIn("created: 2026-12-01", text)
            self.assertIn("updated: 2026-12-03", text)
            self.assertEqual(len(re.findall("diagram-design-profile", text)), 1)

    def test_marker_never_replaces_another_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            save = Path(tmp)
            self.assertEqual(dp.write_marker(save)[0], 0)
            self.assertEqual((save / ".diagram-design").read_text(encoding="utf-8"), "profile: jungle-deck\n")
            (save / ".diagram-design").write_text("profile: pintos-talk\n", encoding="utf-8")
            self.assertEqual(dp.write_marker(save)[0], 1)
            self.assertEqual((save / ".diagram-design").read_text(encoding="utf-8"), "profile: pintos-talk\n")


if __name__ == "__main__":
    unittest.main()
