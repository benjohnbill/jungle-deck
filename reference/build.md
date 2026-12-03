---
scope: The build phase (SPEC D9, D10, D13): stage template, style from the Design section, images, filling slides and notes from BRIEF.md, viewport check, usage guidance
authority: SPEC.md D7, D9, D10, D13. tests/test_build_revise_reference.py checks the rules here
status: revised 2026-12-03 (figures through unmodified diagram-design, ADR 0003); ran on a real presentation before the figures change (author's report 2026-11-04). Figures have not run on a real presentation
---

# Build phase

The `build` phase writes the first draft of the presentation (SPEC D9).
It starts when `BRIEF.md` has `phase: build`.
It ends when the page renders and the student confirms the first draft.

Read these first:

1. `BRIEF.md`. The `Grill` section is your content, and the `Design` section is your style. Do not ask again about a filled slot.
2. `jungle-deck.local.md` (keys: `reference/local-template.md`). You need `display_name` and `python_cmd`.
3. `reference/context.md`. It holds the room, the audience, and the language.

## Start from the stage template

1. Copy `templates/stage.html` to `<save folder>/<slug>.html`. The slug is the `slug` in the `BRIEF.md` front matter.
2. Check `<save folder>/.gitignore`. Add each of these lines that is missing: `_backup/`, `previews/`, `.impeccable/`, `.serve.json`, `.serve.log` (D13). Never edit the `.gitignore` at the repo root.
3. Do not write a page from zero. The template holds the stage runtime: one fixed slide at a time, the `#N` hash, `data-step` reveals, speaker notes on `N`, edit mode on `E`, save on `Ctrl+S`, the `?` shortcut overlay, and the first-open hint.
4. Keep the runtime script and the edit-mode CSS as they are.
5. Keep one `<section class="slide" id="sN">` per slide. Keep each section id stable after the first draft. Every save in revise matches sections by id. A changed id loses the student's edits.
6. Write the section ids into the `Slide theses` table of `BRIEF.md` (column `Section id`).

The template has four example slides: title, code panels, takeaway, closing. Copy the slide shape you need, one section per row of the `Slide theses` table. Delete the example slides you do not use.

## Style

Read the style only from the `Design` section of `BRIEF.md` (D9). The design phase settled it (`reference/design.md`).

When `Source` is `cases/<case>/DESIGN.md`, read that file. Add its "CSS to add" to the page, and draw figures with its parts. For each `Figures from` line, read only that part in the other file. A `Show` line that names a row of the case's "Slides" table or a part in backticks: build that slide from those parts. The density limits below still hold.

- Write the `Tokens` values to `:root` in the page: the six color tokens and the two font stacks. Keep each fallback as `Tokens` marks it.
- Set `--acc` to the `Accent` value.
- Change only the token values on `:root`. Do not add a second color set elsewhere in the CSS.

If the `Design` section has a `TBD`, the design phase is not done. Tell the student, and propose to set `phase` back to `design`. Build nothing until the student answers.

## Images

An image on a slide comes from `evidence/`, like any other evidence.

- Copy the file from `evidence/` into `<save folder>/<slug>.assets/`. The original stays in `evidence/`.
- Reference it as `<slug>.assets/<file>`, a path relative to the page. Never embed an image as a `data:` URI.
- Use `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, or `.avif`. The revise server does not serve `.svg`: convert an SVG to PNG first.

## Fill the slides

Fill each slide from its row in `BRIEF.md`.

- **Theses.** Put each thesis on its slide verbatim, as `Slide theses` records it. Do not rephrase, shorten, or fix it. If a thesis does not fit the slide, change the layout or the font size, or ask the student. Do not change the words.
- **Title slide and closing line.** Put them on the first and the last slide, verbatim.
- **Evidence.** Fill evidence panels only from real runs saved in `evidence/`. Use the file that the `Evidence list` names for that slide. If the log is missing, re-run the command from the `How it was made` column in `source_repo`. Save the output to `evidence/` first, then paste from that file. Never invent output, and never type output from memory. You may cut lines from a log; mark each cut with the template's `c-dim` elided line (`⋮ 생략`).
- **Lock the evidence.** In edit mode the student can change every element that holds text of its own. Put `data-evidence` on each element that holds real run output: the `<pre>` of a log, a figure with a screenshot. The page locks it and everything inside it. Explanatory code and diagram boxes that you write stay editable. Give a diagram box the class `box` (or the attribute `data-box`), so the student can change its width. Do not set the size classes `jd-t-*` and `jd-w-*`: they are the student's size steps.
- **Terms.** Give each term in `Terms to define on screen` its on-screen definition on the slide that the table names. Do not leave a definition only in the speaker notes.
- **Speaker notes.** Read the `Script` slot.
  - It holds a script: put each slide's part into that slide's `<aside class="notes">`, as the student confirmed it. Then replace the slot text with `build에서 노트로 옮김 — 이후 수정은 페이지에서`. From now on the page notes are the script; the student edits them on the page.
  - It says `없음 — build가 가벼운 노트를 씀`: write each notes block as a light suggested script: one or two short lines per step, in the student's language. The student speaks in their own words.
  - Tie a line to a step with `<span class="st">▸N</span>`.
- **Speaker name.** Use `display_name`. When it is `""`, leave the name off the title slide.

## Figures

The presentation is visual first. A slide whose `Show` line names an order, a branch, a path, a layout, or a quantity gets a figure under its thesis, with `data-step` reveals. Use bullets only for a list with no shape.

The slide belongs to jungle-deck, the diagram belongs to diagram-design (ADR 0003). `vendor/diagram-design/` is an unmodified upstream copy. Follow its `SKILL.md` for the diagram: type, layout, connectors, labels, checks. The rules in this section are standing instructions for it, and they win where the two disagree.

- A few labeled boxes that the student may retype: HTML boxes with the class `box`. Arrows, a sequence, a flowchart, a memory layout, or a chart: one diagram-design figure, inlined as an `<svg>`. Edit mode cannot change SVG text, so the student asks for a figure change in revise.
- Never link an `.svg` file. The revise server does not serve it.

### Before the first figure

Run once per presentation, from the skill directory:

```
<python_cmd> scripts/diagram_profile.py --marker <save folder>
```

It writes the diagram-design profile `jungle-deck` to `~/.diagram-design/profiles/jungle-deck.md` and the marker `<save folder>/.diagram-design` (`profile: jungle-deck`). For diagram-design, the project root is the save folder. The profile maps every color and font to a deck token, so the style-guide gate passes and asks nothing. Exit 1: the save folder has a marker for another profile. Show it to the student and ask before you change it. Exit 2: the vendored style guide changed shape. Stop the figures and report it (see "Verification state" in `SKILL.md`).

### Standing instructions for diagram-design

- **Work unattended.** Do not stop at "Confirm before drawing" or at the output dials. Decide the type, the size, and the cuts yourself, and put them in one line of your report, with what you left out.
- **Select before you draw.** Your input is the slide's row in `BRIEF.md`: the thesis, the `Show` line, and the slide's notes. Draw only what the `Show` line names. With no `Show` line, draw only what the thesis and the notes name (D10: selecting by the thesis is not cutting for time). When the audience needs one neighbour to place the point, keep it as one node in `muted` with no accent and no step of its own. Put the accent on the path the speaker talks through, and only there.
- **Budget.** 6 or fewer nodes, rows, or bars, and 4 or fewer steps. When the `Show` line needs more, the slide holds two points: split it into two slides and report the split.
- **Nodes state the mechanism and its condition.** Name the concrete thing in each node: the function, field, register, or value (`sys_write()`, `f->R.rax`). Label each branch and transition with the real condition (`fd == 1`, `!is_user_vaddr(buf)`). Take these words from the slide's notes. Identifiers are technical content, so they keep their case and use the mono font, also in node names. The all-caps, 14-character limit for arrow labels (diagram-design § 6 rule 2) applies to plain words only.
- **No motion layer.** Do not use `data-motion-*` or a script. Put each story beat in `<g data-step="N">`, numbered 1, 2, … in the order of the notes (`▸N`). Context the audience needs from the start (actors, lifelines, axes) has no `data-step`. stage.html reveals `[data-step]`. Put a needed `transform` on a nested `<g>`: the stage's CSS `transform` replaces a `transform` attribute on the step group itself.

### Size, type, and contrast on a projector

- **The slot sets the viewBox.** A full-width slot under a slide heading is about 1180 × 440 px at 1280×720. Use the `presentation` type ramp of `references/output-spec.md` with a viewBox no larger than the slot: `0 0 1160 440` for a full-width slot, `0 0 560 440` for a half-width one. Do not use the `slide-16x9` preset: it fills the whole slide, and in the slot it renders at about 0.6 scale. A wide slot can turn a top-down type (a flowchart) left to right. Keep the type's exit rules.
- **Type floor.** In viewBox units: 16 or more for node names, 14 or more for every other label (conditions, arrow labels, sublabels, values, group names), 12 or more for ticks, tags, and eyebrows. These floors replace the role sizes in `output-spec.md` and in the profile's Typography table, and nothing goes below 12, also where `output-spec.md` allows a dense-annotation exception. When text does not fit, cut words or split the figure.
- **Lines and fills.** Lines that carry meaning (node border, connector, lifeline, axis, divider) are a solid color with no `opacity`: stroke 2 for node borders and connectors, 1.5 for lifelines and dividers, 3 for the focal node and the headline path. A node fill must measure 1.25:1 or more against the slot background, or it is decoration. The profile's `paper-2` (the 12% ink mix) passes on light and dark decks.
- **Measure contrast with the deck's real values.** The profile holds `var(--…)`, not hex values. Resolve each color against the deck's `:root` hex values (and each `color-mix()` fill) before you apply the contrast contract of `references/style-guide.md`.

### Build one figure

Each figure has a working file: `<save folder>/figures/<section id>-fig.html` (`s3-fig.html`; a second figure on one slide is `s3-fig2.html`). The file name sets the ids of the figure, so it must be unique in the deck. Keep the working files: revise changes a figure there.

1. Write the working file as diagram-design's `SKILL.md` § 10 says, from `assets/template.html`. Remove the Google Fonts `<link>`: the profile's font source is `system`. Replace the template's `:root` block (its `--color-*` and `--font-*` hex and font tokens) with an `html { … }` rule that sets the deck's base tokens and fonts (`--paper`, `--ink`, `--acc`, `--mut`, `--grid`, `--panel`, `--font-body`, `--font-mono`) to the deck's values, and point the page rules at them. This rule only previews the figure in the deck's colors. Never set the tokens on `:root`: the export carries `:root` into the SVG, and the figure then ignores the deck's theme. Leave the SVG's own colors as the profile's tokens.
2. Run diagram-design's checks from the skill directory, and fix every finding as the message says:

   ```
   <python_cmd> vendor/diagram-design/scripts/self_check.py --offline <working file>
   <python_cmd> vendor/diagram-design/scripts/verify_geometry.py <working file>
   ```

   `<python_cmd>` replaces every `python3` in a diagram-design command.
3. Render and look (diagram-design § 10, step 6) only when `vendor/diagram-design/scripts/export_png.py` runs. It needs Playwright. When it fails to start, skip this step: "Check the render" and the student's preview cover it.
4. Export the figure:

   ```
   <python_cmd> vendor/diagram-design/scripts/export_svg.py --system-fonts <working file> <save folder>/figures/<section id>-fig.svg
   ```

   The export scopes the figure's CSS to its root id, prefixes its `<defs>` ids, and keeps `data-step`. This step is jungle-deck's export request, so diagram-design § 12 ("never produce export files unprompted") does not block it.
5. Put the exported `<svg>…</svg>` into the slot on the slide, without the `<?xml …?>` line, and delete the `.svg` file. Add `style="width:100%; max-height:70vh; display:block"` to the `<svg>` tag. Change nothing outside the slot.

## Time is background

The 2-minute talk is background, not a gate (D10).

- No timer check. Do not count words, time the notes, or block the draft on a time estimate.
- Do not cut content only to fit a timer. Cut a slide only when the story or the density limits below need it.
- The `data-sec` value on a notes block shows as "참고 시간" in the notes panel. It is a pace hint, not a limit. Do not check the page against it.

## Viewport and density

The page shows on a large monitor in a bright room. Every slide must fit the screen with no scroll.

- The template already holds the viewport contract from `vendor/frontend-slides/viewport-base.css`. Keep it. Every slide is one viewport high, with `overflow: hidden`.
- Do not load the installed `frontend-slides` skill in build (ADR 0002). Its 2.x versions require a fixed 1920×1080 stage, which breaks this contract.
- Use the template's `clamp()` size tokens for new text. Do not set a fixed `px` font size.
- Keep each slide within these density limits (from frontend-slides 1.0; 2.x replaced the table with density modes):

| Slide type | Maximum content |
|---|---|
| Title | 1 heading, 1 subtitle, 1 optional tagline |
| Content | 1 heading and 4–6 bullets, or 1 heading and 2 paragraphs |
| Code or log | 1 heading and 8–10 lines per panel |
| Grid | 1 heading and 6 cards |
| Image | 1 heading and 1 image, height at most 60vh |
| Figure | 1 heading and 1 figure: 6 or fewer nodes, rows, or bars, and 4 or fewer steps |

- If a slide goes over a limit, split it into two slides, or cut log lines. Never scroll, and never shrink text below the template's tokens. A split adds a row to `Slide theses`. Its thesis follows the proposal rule (`reference/grill.md`).

## Check the render

Run the layout check once, from the skill directory:

```
<python_cmd> scripts/check_layout.py <save folder>/<slug>.html
```

It renders every slide with every step shown, at 1280×720 and 1920×1080, and prints one line per section: `ok`, or the overflow and overlap it found. Exit 0: every section fits. Exit 1: fix each listed section (split it, or cut log lines, as in "Viewport and density"), then run it once more. `small text` names figure text under 12 px: make the viewBox no larger than the slot, or split the figure. Do not lower the font size. Exit 2: read the error line. Exit code 3 means no headless browser (Chrome, Chromium, or Edge) was found: skip the check (D15).

Do not write a screenshot tool of your own, and do not run a screenshot-and-fix loop. The script cannot judge looks, a step that never shows, or an image that does not load: the student opens the page and gives that feedback (Finish, step 4).

Write any fault you cannot fix into `Open issues for revise` in the `Build` section of `BRIEF.md`.

## Finish

1. Fill the `Build` section of `BRIEF.md`: the page file and the open issues.
2. Start the revise server now, as in "Start the server" of `reference/revise.md`, so the student sees the draft at the address that saves.
3. Give the student three lines in the terminal, in Korean:
   1. How to open: the server address `http://127.0.0.1:<port>/<slug>.html`.
   2. The keys: `→` next, `N` notes, `E` edit, `Ctrl+S` save, `?` all shortcuts.
   3. After an edit: "고친 뒤 저장하고 에이전트에게 말해 주세요".
4. Ask the student to look through the first draft in the browser and say what to change, or confirm it. Wait for the answer.
5. Move `phase` to `revise` only when the student confirms the draft. A rendered page is not enough. In the same edit, set `updated` and rewrite `Next action`. Example: "Student edits and saves in the browser, then says 저장했어; read the last line of .serve.log."
6. Then read `reference/revise.md`.
