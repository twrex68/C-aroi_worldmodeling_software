# Author ruling R16 — flat sheets canonical, world waters named, peninsulas, Riftlands extent, folders

**Given 2026-09-19** in the S6 session (gazetteer batch 1). Chain: ... R14 -> R15 -> R16.

## R16-1 — The FLAT sheets are the working source art

Plates, crops and any author-facing imagery come from the **flat hill extent** maps (and the
flat world map), not the old textured/"no grid" art, which the author is removing to avoid
confusion. Verified 2026-09-19: all eleven flat hill-extent sheets match the extraction mask
frames pixel-for-pixel, so no re-registration is needed:
lp `Lishan and Palantine V2 flat hill extent.png` · alturasia `Altruëasia v2 flat hill
extent.png` · arisca_ulthwain `Arisca and ulthwain flat hill extent.png` · ela_tarem
`Ela Tarëm hill extent.png` · kal_torith `Kal Torith flat hill extent.png` · kal_ushar
`Kal Ushar update flat zoom hill extent.png` · karas_guran `Karas Guran flat hill extent.png`
· kethara `Kethara Detail flat hill extent.png` · maris `Maris Flat hill extent.png` ·
sironia `Sironia flat hill extent.png` · polnaria `Polnaria V2 with hills.png`.

## R16-2 — Riftlands corruption extent (refines R15-6)

The corruption covers the **full basin**, and additionally **seeps ~1 mile beyond the basin
edge, fading rapidly** from the rim. (R15-6's "peters out a few miles from its rim" is
superseded by this wording.) The physical-anomaly field in later layers uses this extent.

## R16-3 — LP lake names

| ID | name |
|---|---|
| LP-CARRAND-A | **Carrand Sea** (largest lobe of the three-lake system) |
| LP-CARRAND-B | **Wuran Lake** |
| LP-CARRAND-C | **Osul Lake** |
| LP-LAKE-02 | **Huira Lasa** (Lake Huira) |
| LP-LAKE-03 | **Lake Saral** |
| LP-LAKE-04 | **Lake Lantyr** |
| LP-LAKE-05 | **Dainbalu Lake** |

## R16-4 — World waters named; annotation file registered

Source: `Review/Cëaroi New World Map flat oceans and seas.png` (author-annotated). The red
circles distinguish **which water is called what by people on Cëaroi — they are naming
regions, NOT precise borders.** Registered names:

| ID | name | notes |
|---|---|---|
| W-SEA-IRIDESCENT | **The Iridescent Sea** | northern polar sea, spans the map top |
| W-OCN-JENTI | **Jenti Ocean** | west of LP/UA, wraps the map edge toward Ela Tarëm/Sironia |
| W-OCN-RUNIRIC | **Runiric Ocean** | north-central |
| W-OCN-GORAS | **The Endless Ocean / Goras Ocean** | dual name; central-eastern |
| W-SEA-CYERAS | **The Great Southern Sea / Cyeras Sea** | dual name; southern band |
| W-SEA-PALAN | **Palan Sea** | enclosed sea in eastern LP |
| W-SEA-LIBERA | **Libera Sea** | west of the strait, between LP and UA west coasts |
| W-SEA-KUNIS | **Kunis Sea** | the large enclosed LP–UA sea east of the strait |
| W-SEA-HOLSEIN | **Holsein Sea** | enclosed sea in Alturasia |
| W-STRAIT-MINITH | **Minith Strait** (labeled "Strait") | narrowest point marked by the author's yellow line, registered native (1370, 2177) on the 8192×3848 world frame |
| W-ISL-HOTSPOT | hotspot island | author's red dot ≈ native (308, 2030) ⇒ ~13.5°E, 4.7°S — confirms R15-5's 5°S 13°E and that the world frame's left edge is 0°E |

## R16-5 — The two connecting peninsulas (magenta circles)

The author circled in pink/magenta: the **northern (LP) peninsula** — registered bbox native
x 1163–1735, y 1418–2159 — and the **southern (AU) peninsula** — bbox x 918–1493,
y 2182–2772 — facing each other across the Minith Strait. Together they are the "connecting
LP–UA peninsula" jungle/plains region of R14-2 (Angthran/Iruth terminology candidates).
IDs: **W-PEN-LP-N**, **W-PEN-AU-S**.

## R16-6 — Review folder conventions

Inside `Review/`: **`3rd party Reference images/`** — external references (art style, feature
examples); **`Cearoi reference images/`** — the author's exports, overlay maps and drawings;
**`overlays and ai output/`** — AI-generated images (plates, renders for review). Claude
places its review imagery in `overlays and ai output/` going forward; versioned run
directories under `modeling/intermediates/` remain the reproducibility record.
