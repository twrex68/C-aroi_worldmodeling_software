# Style synthesis: session and reproduction

Date: 2026-09-23. Authority: the author's direct request to review the third-party image folder, propose three topographic illustration styles and record programmatic generation descriptions; R73-1 for preservation/tracking.

## Current deliverables

- `STYLE_GUIDE.md`: three style descriptions and full prompts; shared array-rendering method, input contracts, palette anchors, scale treatment, contour rules and validation requirements.
- `styles_v1.json`: exact proposed palettes, lighting, typography and linework controls; complete prompts.
- `design_board_v2/STYLE_COMPARISON.png`: final palette/graphic-treatment board. No terrain image is claimed.
- `design_board_v2/*_prompt.txt`: three standalone prompts.
- `design_board_v2/REFERENCE_INDEX.md`: all 41 filenames and their observed contributions.
- `reference_review_v3/contact_01.jpg` through `contact_05.jpg`: the successful complete contact-sheet set.
- `reference_review_v3/report.json`: original dimensions and source hashes for all 41 images.
- `PROVENANCE.json` within the successful reference and board generations: inputs, code, environment and output hashes.

Eight references were also viewed individually at larger display size: R02, R04, R05, R10, R15, R18, R33 and R41. The contact-sheet set covers every reference, including the AVIF. No web sources were necessary for this visual synthesis. No packages were installed.

## Reproduction

Run from the project root in PowerShell. Use a new absolute output directory on every run; existing directories are refused. The bundled runtime used here was:

`C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe`

```powershell
$stylePython = 'C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
$styleRoot = (Get-Location).Path
& $stylePython 'v3_new_world/modeling/scripts/c1_tracked_run_v1.py' --authority 'User style study; R73-1' --why 'Repeat reference review' --requested-by 'author via Codex' -- 'ChatGPT/map_style_synthesis_20260923/scripts/reference_contact_sheets_v4.py' --out "$styleRoot/ChatGPT/map_style_synthesis_20260923/reference_review_REPLAY_01"
& $stylePython 'v3_new_world/modeling/scripts/c1_tracked_run_v1.py' --authority 'User style study; R73-1' --why 'Repeat style package' --requested-by 'author via Codex' -- 'ChatGPT/map_style_synthesis_20260923/scripts/package_style_study_v2.py' --out "$styleRoot/ChatGPT/map_style_synthesis_20260923/design_board_REPLAY_01"
```

The board packager intentionally consumes the original successful `reference_review_v3/report.json`, preserving its reference IDs. It consumes the current bytes of `STYLE_GUIDE.md` and `styles_v1.json` and records their hashes. Preserve those exact input bytes to reproduce this study. PIL and NumPy were available in the bundled runtime. The full terrain-renderer recipe in the guide is not implemented by these packaging scripts.

The tracked wrapper does not automatically discover outputs under `ChatGPT/`. Each successful producer therefore writes the standard project provenance sidecar explicitly, while the wrapper still records the run in `RUN_LEDGER.jsonl`. A zero count of automatically discovered generations in that wrapper log is expected here.

## Preservation and issues encountered

- Contact script v1 produced four pages, then failed on one Windows path longer than the ordinary path limit. Its partial output is kept in `reference_review_v1/`.
- Contact script v2 had a Python string-escaping error while adding extended-path support; it produced no new generation.
- Contact script v3 used a safely constructed extended-path prefix, completed all 41 images, and wrote the inventory and provenance. This is the reviewed reference generation.
- Contact script v4 adds `--out` for future immutable reruns. Its rendering logic is unchanged from the successful v3.
- Package v1 completed successfully. Package v2 preserves it and makes the first two type samples serif, matching their style descriptions, while adding an output-directory argument. Final board: v2.
- Both successful board generations validate palette lengths, light/scale weight sums and reference IDs. The final board was visually inspected.
- The project's newer `c1_generation_registry_v5.py` is the installed v4 successor with a fix for newer provenance sidecars that omit the old code/input blocks. Registry maintenance uses that compatible successor; this study does not edit either registry producer.

No terrain or climate producer was run. No accepted geometry, root ruling, current-state manifest or house-style selection was edited. These remain three proposals for the author to choose among or combine.
