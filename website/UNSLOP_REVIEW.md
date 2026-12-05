# Unslop review

Checklist: Unslop by Damir Sokolovsky, `skills/unslop/references/signs.md`, commit 620163e, CC BY 4.0 (credited in `THIRD_PARTY_NOTICES.md`). Reviewed on 2026-12-01 and 2026-12-02 against the direction in `UI-SPEC.md`.

## Screenshots opened

Three, the stage limit:

1. QA run 1, `desktop-home.png` (1440 wide).
2. QA run 1, `tablet-text-200.png` (768 wide, 200% text).
3. QA run 2, `phone-text-250.png` (390 wide, 250% text).

The run 4 screenshots were not opened. Their state comes from measurement instead: `phone-text-250.png` is 390 by 15,705 px and `tablet-text-200.png` is 768 by 8,819 px, both under the 16,384 px full-page capture limit, and run 4 passed 40 of 40 checks, including no horizontal overflow and no squeezed text at 200% and 250%.

Run 5 (2 Dec, after the phone fix below): the four phone captures. `phone-404-250.png` whole; `phone-home.png`, `phone-expanded.png` and `phone-text-250.png` as full-resolution crops of the bench table and the chart; and `phone-text-250.png` whole at quarter scale, to check that the 390 by 15,891 px capture does not repeat. It does not.

## Signs found and fixed

| Sign (group) | Where | Fix | QA run that shows the fix |
|---|---|---|---|
| Numbers in mixed formats (type) | Body text in Hoefler Text used old-style figures next to lining Menlo figures, for example "Section 5.1" against "0.0564" (desktop, run 1) | `font-variant-numeric: lining-nums` on the body; Menlo figures stay tabular | 2 |
| Uneven spacing (spacing) | No-break spaces in "n = 10" and "k = 5" set wider than word spaces in Hoefler Text (desktop, run 1) | Ordinary spaces inside a `nowrap` span | 2 |
| Too many type sizes (type) | Ten font sizes, with the minor headings at 16px under 17px body text on wide screens | Six sizes from the 1.25 scale (0.875, 1, 1.25, 1.563, 1.953 and 2.441rem) and one body size | 4 |
| Off-grid spacing (spacing) | Table cell padding and legend gaps of 6px, chart dots of 10px and 14px | 8px padding (4px under 40rem), 8px gaps, 12px and 16px dots | 4 |

## Layout problems found in the screenshots

- Phone at 250% text, run 1: the h1 word "SIMPLE's" was wider than the column, so the page scrolled sideways. Fixed with page edges in px, a 1.563rem h1 on phones, `minmax(0, 1fr)` grid tracks, wrapping code paths, and the chart inside a named scroll region (run 2 passed).
- Phone at 250% text, run 2: the page was 32,395 px tall, twice the capture limit, so the full-page screenshot repeated its top half and did not read cleanly. The first screen's result was also repeated in full in the study section. Fixed by cutting the repeated copy, moving the Section 5.1 test and the closed-form mechanism into disclosures, merging the checks into the methods disclosure and the unrun work into the limits disclosure, turning the seed list into one scrolling row under 40rem, and keeping the chart legend on one line inside the chart's scroll region. The page is now 15,705 px tall at that size (run 4).
- Phone at 390 px, run 4, found in a later review of `phone-home.png`: the bench table was 480 px wide in a 358 px column (`width: max(100%, 30em)`), so 0 of its 6 values were in view, and the chart legend ran 784 px on one line (`white-space: nowrap`), cut after "tie m". At 250% text the chart's minimum widths in rem (18rem for the chart, 4rem for the track, 0.75rem gaps) also put all 21 chart values out of view, and on the tablet at 200% text the two-seed table was 960 px wide in 704. QA could not see any of this, because each overflow stayed inside its own scroll region. Fixed with a table as wide as its column, a legend built from swatch-and-label units that wrap, and px cell padding, chart marks and swatches under 40rem (run 5). Checked in headless Chrome by testing each cell's box against its scroll region: on the phone 6 of 6 table values (12 of 12 with a second seed), 21 of 21 chart values and 6 of 6 legend items are in view; at 250% text the counts are the same, except that with a second seed 6 of 12 table values are in view and the table scrolls; the tablet at 200% shows 12 of 12. The phone page is 15,891 px tall at 250% text.

## Signs checked and not present

- Surfaces and colour: one neutral green-grey ramp, no gradients, glows, washes or coloured shadows; the accent marks only the code's target (the absolute-value bars, the code's-target rows and value) and the selected seed on the chart.
- Type: weights 400 and 500, with 600 only on the verdict label and the absolute-value bars; sentence case, no tracked uppercase labels, no italic (the paper title in `cite` is upright).
- Icons: none, and no emoji.
- Copy: no exclamation marks, no greeting, no hype words, no trailing periods on labels or buttons; every number in the static page comes from `claims.json` or `claims-allow.txt` (site gate PASS).
- Components: no pills or badges; radii 8px for controls, 12px for the table, 16px for the card.
- Chart: one series in the neutral mark colour, one accent highlight, a ring for the compared seed, muted reference lines.
- Motion: none on load; playback is user-started, finite and pausable, and its button is hidden under reduced motion.
- Template check: with another paper's name the page would not fit, because the question, the absolute-value signature and the 21-seed chart all come from this study's one line of difference between text and code.

## Not checked

- Run 4 screenshots by eye (stage limit of three screenshots).
- Run 5 desktop, tablet and step screenshots by eye; only the phone captures were opened.
- A spoken screen-reader session and a usability test with people.
