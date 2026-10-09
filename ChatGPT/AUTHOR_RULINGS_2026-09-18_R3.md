# All-continent hill-art source and terrain interpretation

Execution complete for extraction; see `HILL_ART_STATUS_2026-09-18_R3.md`.
Physical height/roughness generation and visual acceptance are still pending.

Latest author statement supersedes R2's nine-base / one-hill source selection
and any conflicting earlier terrain rule. All Claude v6 terrain remains unapproved.

## Authoritative sources

Use the **hill-art sheet for all ten continents**: coast, water, mountains and
brown hill stamps are extracted from that sheet in its own native frame. Do not
subtract an older base sheet to decide whether a mountain or hill exists.
Older base art and author annotations are comparison/annotation sources only.
Registration must account for a hill export's different zoom or frame, including
Kal Ushar. Previous base-sheet transforms are not silently reused as hill-frame
transforms. Author-marked LP/Alturasia passes and LP freshwater/drainage rulings
remain binding, with annotation-frame correspondence checked.

## Binding terrain translation

- Dense, continuous mountain stamps mean a full mountain range.
- Individual mountain-stamp size and density correlate with height and range
  thickness. Do not assign all ranges one uniform height or width.
- Single stamps or small groups represent lone/scattered mountains or small
  ranges. They usually rise out of the rough country indicated by hill stamps.
- Brown, rounded hill stamps indicate the **extent of badlands, foothills or
  rough country**, not isolated literal hills separated by smooth plains.
- Beside mountain chains, hill stamps mean elevated, rough approaches. Their
  absence means a smoother plain and a more dramatic rise into the mountains;
  do not automatically create a broad rough foothill belt around every range.
- Between lone peaks and small ranges, hill stamps mark the elevated rough land
  those features rise from. Preserve those connecting rough areas.
- Determine rough-country height and type from local geography: more elevated
  badlands-type terrain, foothills as the main type, and hills/rough country
  associated with smaller ranges and eroded orogenies.

## Implementation boundaries

The old detector field named `foot` is a geometric mountain-ink fringe, **not**
an author-approved physical foothill belt. Preserve it as diagnostic evidence,
label it accordingly, and do not apply its old automatic terrain lift. Authored
hill extent governs rough approaches; natural slopes may connect mountains to
plains without inventing a wide rough belt.

The earlier unconditional max(derived foothills, authored hills) terrain recipe
and fixed hill-height interpretation must be reconciled with this ruling before
terrain generation. No new metre values or physical tuning constants have been
approved by this statement. Keep local geography in the terrain model rather
than forcing a single rough-country height/type everywhere.

Glyph-component counts are not individual stamp/peak counts. Connected ranges
merge glyphs; record density and component geometry without claiming that a
merged component measures an individual stamp's size. Resolve per-stamp size
evidence before implementing size-dependent range heights.

New extraction review supersedes the R2 gallery. Preserve both generations on
disk and obtain visual review of the new fields before building elevations.
