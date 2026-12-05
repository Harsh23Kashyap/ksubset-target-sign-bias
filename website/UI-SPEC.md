# UI spec: SIMPLE, Section 5.1, two targets

Written before the site code on 2026-12-01.

## Audience and job

Readers who know gradient estimators for discrete sampling, including the paper's authors. In one visit they should learn what Section 5.1 and Figure 1 of the paper test, how close our reproduction came, what our extension changed (the target vector b), what it measured, and where that measurement falls short. The seed bench lets them open any one of the 21 sealed seeds, read SIMPLE's bias under both targets next to the closed form, compare two seeds and export that evidence as a JSON file that `website/tools/check_export.py` accepts.

## Direction

- Product: a reading of one experiment, set beside a measurement of one line where the paper's text and its released code differ.
- Character: exact, patient, dry.
- World: a printed proceedings page with a code listing beside it, read with a pen. The two lines are b ~ N(0, I) in the text and b = |N(0, I)| in the code.
- Moment: the 21-seed chart of paired differences, the one chart on the page.
- Signature: the absolute-value bars. Wherever the page names the code's target, the two bars around N(0, I) are set in the accent colour, and the same accent marks the code's-target rows in the bench table and the selected seed on the chart. Nothing else uses the accent.

## Type pairing

System stacks only, so the page loads no fonts.

- Hoefler Text (fallback Georgia, serif) for headings, text and controls. Headings at weight 400 and 500, hierarchy from size.
- Menlo (fallback Consolas, monospace) for formulas, seed ids and figures, with tabular figures.
- Scale: 1.25 ratio from 1rem body (1.0625rem on wide screens): 0.875, 1, 1.25, 1.563, 1.953, 2.441rem. The h1 steps from 1.563rem on phones to 2.441rem on wide screens. Body line height 1.6 (1.5 under 40rem), headings 1.2. Lining figures throughout.

## Palette and contrast

Neutral ramp tinted slightly toward green-grey paper, one accent. Ratios are measured by `python3 -m prt contrast website/palette.json`; every declared pair passes its WCAG 2.2 minimum (4.5 to 1 for text, 3 to 1 for UI lines and marks).

| Role | Light | Dark |
|---|---|---|
| Page | #f4f5f2 | #121513 |
| Raised surface | #fdfdfb | #1a1e1b |
| Primary text | #1a1f1c | #e7eae6 |
| Secondary text | #3f4742 | #c0c6c1 |
| Muted text | #58615b | #a0a8a2 |
| Accent (code's target, selection) | #005c37 | #63c795 |
| Control border, chart marks | #6f7872 | #87908a |
| Hairline (decorative) | #d5d9d3 | #2c322e |

## Spacing

Steps of 4px: 4, 8, 12, 16, 24, 32, 48, 64. Inside a group 8 to 16, between groups 24 to 32, between sections 48 to 64. Page edge 16 on phones, 32 on wide screens. Reading measure capped at 68ch.

## Layout archetype

Two-column first screen: the question, what the paper showed, our finding with its denominator and the control on the left; one saved seed's SIMPLE bias under both targets and its D on the right with one action, "Open seed 2001 in the bench". Below it, the paper half ("The paper") then our half ("Our study"), each under headings that name their own setting, each with one closed disclosure (the Section 5.1 test; the closed-form mechanism). Then the seed bench, the one application view: a seed list, an evidence table for both targets, a compare picker, a step-through and an export. The 21-seed chart sits inside the bench. Closed disclosures follow for the other estimators, the limits and unrun work, methods with checks and evidence files, and sources and licenses. Everything stacks into one column under 52rem and holds at 200% and 250% text; at 250% on a phone the page stays under 16,000px tall, so full-page captures do not tile. Added on 2 Dec: the bench table is as wide as its column, and under 40rem the cell padding, chart marks and legend swatches are set in px, so the one-seed table, all 21 chart values and the legend fit a 358 px column at 250% text. With a second seed at that size, the table scrolls inside its region.

## Signature visualisation

The 21-seed chart: one row per seed, its paired difference D (SIMPLE bias with the code's target minus with the text's target) as a dot on a shared horizontal axis, with reference lines at 0, the 0.01 tie margin and the cohort mean, and the 95% bootstrap interval as a shaded band. Dots are the neutral mark colour; the selected seed is the accent and a compared seed is a ring. The legend wraps inside the chart's scroll region, and each swatch stays with its label (changed on 2 Dec: the one-line legend was cut after "tie m" on a 390 px phone). Every value comes from `data.json`, which `build/project_data.py` projects from the validated results.

## Control states

- Seed list: radio buttons in a grid, one scrolling row under 40rem; the checked seed gets an accent border and left rule; focus is a 3px outline in the text colour.
- Compare picker: a native select with a visible label; "None" shows one column.
- Step-through: "Step through", "Pause" and "First seed" buttons; "Step through" is hidden under reduced motion, where the chart already shows every seed at once; playback stops after 21 steps, pauses on a hidden tab and never starts on its own.
- Export: one button; the status line under it states the file name after the download starts.
- Loading: `aria-busy` status line; error: an explained message with a Retry button.
- All controls are at least 44px tall.

## Motion

None on load. Playback moves the selection one seed at a time every 700 ms. Colour changes on hover and focus only, no transforms.

## Copy tone

Plain statements with denominators. Sentence case, no exclamation marks, no trailing periods on labels and buttons. The differing ordering result stays in the limits disclosure, framed as a difference in seed set, and never in a heading of its own on the first screen. Every number in the static page comes from `claims.json` display values or `website/claims-allow.txt`.

## References used

1. The paper, Section 5.1 and Figure 1 (arXiv 2210.01941v2): the estimator names and their order in the bench and the disclosures follow the figure, and the bench reports bias because the primary endpoint is SIMPLE's bias.
2. The released code's target line, read but not run (its license allows noncommercial research use only, so nothing is copied): the absolute-value bars became the signature.
3. Unslop by Damir Sokolovsky, `references/signs.md` (CC BY 4.0, commit 620163e): one accent used in two places, sentence-case labels, no pills, glows or gradients, one chart with one highlighted mark.
4. WCAG 2.2 contrast minimums: the pairs in `palette.json` and the 3px focus outline.
