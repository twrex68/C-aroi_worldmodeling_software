# Cëaroi — Folder Structure

Four-track structure adopted 2026-09-11. Read this doc first when opening the project after time away.

## Tracks (the four working prompts)

The project has four independent prompt tracks. Each has its own master prompt in `prompts/`:

1. **Physical model (PHYS)** — the planet's rock, air, water, light. L0–L8 pipeline. Prompt: `prompts/CEAROI_MASTER_PROMPT_physical.md`.
2. **Setting & culture (SETCUL)** — biomes, minerals, peoples, nations, religions, languages. Consumes canon_final as ground truth. Prompt: `prompts/CEAROI_MASTER_PROMPT_setting-culture.md` (when written).
3. **TTRPG (TTRPG)** — game mechanics, stat conversions, campaign notes. Prompt: `prompts/CEAROI_MASTER_PROMPT_ttrpg.md` (when written).
4. **Novel (NOVEL)** — manuscript, continuity log, narrative craft. Prompt: `prompts/CEAROI_MASTER_PROMPT_novel.md` (when written).

## Top-level layout

```
Cëaroi Worldbuilding/
├── CEAROI_FOLDER_STRUCTURE.md      ← this file
├── CEAROI_GLOSSARY.md              ← cross-track glossary (grows over time)
│
├── prompts/                        ← the four track master prompts
│   └── CEAROI_MASTER_PROMPT_physical.md   ← physical-model prompt
│
├── reference/                      ← canonical reference material
│   ├── CEAROI_WORLD_REFERENCE.md
│   ├── CEAROI_PLANETARY_REFERENCE.md
│   ├── CEAROI_ACTINOSOME_PHOTOBIOLOGY.md
│   ├── CEAROI_CONTEXT_FILE.md
│   ├── CEAROI_DUAL_TRACK_SEPARATION.md
│   ├── CEAROI_WORLD_OUTLINE.md
│   └── external/                   ← 3rd-party guides + external sources
│       ├── artifexian-worldbuilding-reference.md
│       ├── madelinejames-worldbuilding-guide.md
│       └── worldanvil-cearoi-wiki.md      ← Tyler's own Cëaroi wiki on World Anvil
│
├── canon_final/                    ← LOCKED canon; do not edit without confirmation
│   ├── 00_INDEX_AND_REVIEW.md
│   └── 01–06 narrative + refresher pairs (six topics × 2 = 12 files)
│
├── layers/                         ← physical-model audit trail
│   ├── CEAROI_L1_MAP_ANALYSIS.md through CEAROI_L5_POLAR_SHEETS.md
│   ├── CEAROI_L1_climate_framework.svg
│   ├── CEAROI_L2_plates.svg
│   ├── backside_tectonics.json, farside_geometry.json
│   ├── l4_validation.txt, o_orogeny.json
│   └── (L6/L7/L8 state docs will be added post-Alturëasia)
│
├── maps/                           ← pointer only, actual files in Pictures
│   └── README.md                   ← says the map library lives at:
│                                     C:\Users\Zakalwe\Pictures\Cëaroi\Claude output\
│                                     (with Review\ subfolder for author-marked sheets)
│
├── wiki-notes/                     ← empty; scratch/wiki-style notes
│
├── novel/
│   └── manuscript/                 ← empty; chapter files go here
│
├── ttrpg/
│   ├── campaign-notes/             ← empty; session notes go here
│   └── stat-conversions/           ← empty; stat blocks (PF2e/5.5e) go here
│
└── _archive-legacy/                ← superseded / historical, NOT deleted
    ├── Claude-outputs-old-snapshot/  (older canon copies, WIP outputs)
    ├── renders-old-previews/          (L1/L2/L3 preview images)
    ├── canon_v3era-device/            (the device's pre-reorg canon)
    └── loose-old-maps/                (G6/L4/L5 image files from root)
```

## Maps live outside this folder tree

The active map library is at **`C:\Users\Zakalwe\Pictures\Cëaroi\Claude output\`** (note: singular "output", no "s"). Its **`Review\`** subfolder holds author-marked sheets (grid, no-grid, marked variants) for extraction. This location is hard-coded in canon docs and subagent code — leave it there.

## Naming scheme (new files, going forward)

```
CEAROI_[TRACK]_[TYPE]_subject[-qualifier][_vN].md
```

- **TRACK** — `PHYS`, `SETCUL`, `TTRPG`, `NOVEL`. Omit for cross-track (glossary, this doc).
- **TYPE** — `MASTER_PROMPT` (with underscore, legacy convention retained across all four prompts), `REFERENCE`, `PROFILE`, `STAT`, `SESSION`, `CHAPTER`, `LOG`, `NOTE`. Existing categories keep their names.
- **subject** — lowercase-hyphenated: `kal-ushar-federation`, `the-salt-road`. Deliberately visually distinct from the upper-case structural tokens.
- **qualifier** — optional: `-grid` / `-nogrid` for map pairs, `-draft` / `-final` for chapters.
- **vN** — only when a prior version is worth keeping (matches existing `_v2` convention).

Examples:
- `CEAROI_SETCUL_PROFILE_kal-ushar-federation.md`
- `CEAROI_TTRPG_STAT_storm-adept.md`
- `CEAROI_TTRPG_SESSION_2026-09-10_first-landing.md` (ISO date first for chronological sort)
- `CEAROI_NOVEL_CHAPTER_03_the-crossing.md`

Map sheets keep their legacy `CEAROI_L<n>_<description>[_grid|_nogrid][_v2].png` pattern.

## Ground rule for the existing corpus

Everything that already existed at reorg time was **moved, not renamed** — filenames are cited across canon docs, layer logs, and prompts. The scheme above governs **new** files only, plus anything ambiguous today (use the renaming Skill for backlog cleanup).
