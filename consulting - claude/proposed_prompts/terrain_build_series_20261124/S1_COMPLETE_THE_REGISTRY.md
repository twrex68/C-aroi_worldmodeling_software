# S1. Complete the registry

**Goal.** Every decision of the author that fixes geography has a row with the author's exact words, and every LP row has a locator that covers the ground the ruling governs.

**Why.** The 24 November audit read six ruling files and the decision log from D-35. Of 84 geography decisions, 16 had no row and 7 were recorded in part. The missing ones were mostly sheet-wide rules (the outlet rule for closed basins, the floor heights inside mountains, the island contract) and individual basin routes. About 140 ruling files have not had this check.

**Read.** `obligations/README.md`, `records/FULL_HISTORY_AUDIT.md`, `terrain_progress_audit_20261124/checks/MISSING_ROWS_RESULT.json` and `SAMPLE_40_RESULT.json`.

## Work

1. **Sweep every source for missing rows.** All `AUTHOR_RULINGS_*.md` (root and `ChatGPT/`), `AUTHOR_DECISION_QUEUE.md`, the decision log, the approval files in `profiles/`, `AUTHOR_GAZETTEER_TABLES.md`, the dated author entries in `AGENTS_LOG.md`. One reader per batch of files, fresh and scoped, on the lowest capable model; a second reader checks a sample of each batch. For each file: every decision that fixes a level, position, extent, class of ground, drainage relationship, dimension or name, and the row that covers it.
2. **Add rows.** Copy the author's words from the file by script, not by hand, so quotes are character exact. A sheet-wide rule is a row with carrier STANDING_RULE and a whole-sheet locator on each sheet it governs.
3. **Split bundled rows.** The seven R127 continent rows name examples and drop routes. Make one row per basin route, each with its basin and its receiver.
4. **Locate routes, not only basins.** A routing ruling governs the ground between the basin and its receiver. Give each route row a corridor locator.
5. **Narrow over-broad locators.** Rows about one fjord sub-district (LP-3, LP-F6) are located by the whole fjord district mask. Bind them to their own extent.
6. **Bind the ten LP rows without locators**, or record why a row has no place (a category definition is a rule, not a place).
7. **Record the Carrand lobe outlines** in native coordinates, with the origin of their local frame.
8. **Re-check every quote.** Run a script over all rows: `author_verbatim` must be found in `source_file` character for character. The audit found five of forty inexact.
9. **Surface conflicts.** Where two rulings on the same subject differ, apply the author's precedence rule (a specific ruling survives a later general one) and put every remaining pair to the author in one batch. Known pairs: R121-2 against the 23 November answer on range fronts; R121-3 against the 23 November answer on small plateaus; R104-4 against R127 for basins P1 and P4; the core-dominance rule of R151.

## Pass

- A second independent sample of 60 rows against sources: no wrong row, quotes exact.
- A second independent miss check on ten files not used in the sweep's own checking: no missing geography decision.
- `REGISTRY.json` and `REGISTRY.csv` equal; crosswalk rebuilt with no alias claimed twice; suite green.

## Stop

- A decision whose reading is uncertain: do not write the row on your reading. Add it to the batch for the author with the quote.
- Miss rate in the second check above 3%: the sweep method is not working. Stop and change it before continuing.

## Needs from the author

One batch of conflicts and unclear readings, each with the two quotes side by side.
