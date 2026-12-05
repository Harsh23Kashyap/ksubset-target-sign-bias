# Study site

The site for this study of SIMPLE, Section 5.1. Design notes are in UI-SPEC.md.

- `npm ci && npm run build` writes `dist/` with `index.html`, `404.html` and `data.json`.
- `build/project_data.py` writes `public/data.json` from the validated 21-seed results only and stops if a validation failed or an input hash changed. `npm run check` (`build/check_projection.py`) compares every projected field back to `claims.json` and `results/`.
- `python3 website/tools/check_export.py <file>`, run from the package folder, checks a seed-bench export.
- Every number in the page text comes from `claims.json` display values or `claims-allow.txt`.
