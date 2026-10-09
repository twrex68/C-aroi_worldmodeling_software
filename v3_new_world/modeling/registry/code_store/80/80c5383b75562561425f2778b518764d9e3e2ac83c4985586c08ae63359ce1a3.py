"""Record writer (S12): CEAROI_S12_RANGE_ATLAS_2026-09-24.md + ADQ-91..93, from the range-type proposal json.
    python write_range_atlas_doc_v1.py <proposal.json>"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
p = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
names = {"lp": "Lishan & Palantine", "kethara": "Kethara", "karas_guran": "Karas Guran", "arisca_ulthwain": "Arisca & Ulthwain",
         "alturasia": "Alturasia", "ela_tarem": "Ela Tarëm", "kal_ushar": "Kal Ushar", "kal_torith": "Kal Torith", "maris": "Maris",
         "sironia": "Sironia", "polnaria": "Polnaria"}


def compass(b):
    if b is None:
        return "—"
    return ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"][int((b + 11.25) // 22.5) % 16] + f" ({b}°)"


now, new = p["summary"]["now"], p["summary"]["proposed"]
L = ["# The range atlas and the proposed mountain types (2026-09-24, S12; R88-2)\n",
     "> **Why this exists.** The author (R88): *\"not all ranges should be himalayan there should be a mix, that sounds high, recheck. "
     "show me the ranges numbered like we did with islands, and your best reasoning on the mountain type and where the front range sits.\"*\n",
     "## The finding\n",
     "The recheck confirms the author's reading.\n",
     f"- **Today: {now['himalayan']['n']} of the {p['summary']['n']} drawn ranges are typed himalayan, about "
     f"{round(100 * now['himalayan']['area_share'])}% of all range area.**",
     "- Every one of them is a `derived_candidate_v7` district class. The only author-resolved one is LP-E008.",
     "- The derivation evidently typed every large, wide interior range as a collision belt, so size alone decided the type.",
     "- The collision rule (canon_final/02: \"collision sutures are the TALLEST ranges\") makes collisions rare and specific: two "
     "continents meeting. Most of the world's ranges should be arcs on ocean-facing margins, older folded belts, rift shoulders "
     "and eroded old belts.\n",
     "**The proposed mix:**\n",
     "| type | ranges | share of range area |", "|---|---|---|"]
for k, v in sorted(new.items(), key=lambda t: -t[1]["area_share"]):
    L.append(f"| {k} | {v['n']} | {round(100 * v['area_share'])}% |")
L += ["\n**Evidence used for each range:**",
      "- the drawn geometry (`rf1/range_atlas`, measured: axis, length, width, envelope, sea distance and side, island or mainland);",
      "- the district records (status and the author's notes);",
      "- the L2 marine registry v2 (CB-01, the named volcanic arcs, the hotspot);",
      "- the island gazetteer v3 (volcanic islands);",
      "- canon_final/02's plate map (B1–B10; **back-derived on the OLD map, so used here as a hypothesis, not proof — R47**);",
      "- the tectonics method (collision > arc > hotspot in height; arcs on ocean-facing margins; old belts lower, wider, rounder).\n",
      "**Plates** (`Review/overlays and ai output/S12_range_atlas/`):",
      "- `<sheet>_range_atlas_plate.png`: numbered ranges, coloured by their CURRENT class;",
      "- `<sheet>_range_type_proposal_plate.png`: coloured by the PROPOSED type, with an arrow to the side the front faces;",
      "- `RANGE_TYPE_PROPOSAL_all_sheets_v1.png`: all eleven sheets.\n",
      "**What \"front\" means here, by type:**",
      "- **Collision:** the thrust front faces the DOWNGOING plate, and the hinterland shelf lies behind it.",
      "- **Cordillera or volcanic arc:** the steep flank faces the trench, that is, the ocean.",
      "- **Rift shoulder:** the escarpment faces into the rift.",
      "- **Alpine, old glaciated or dissected:** symmetric unless stated. LP-R02 (the Riftlands ring) faces INWARD, toward the basin.\n",
      "## Three flags that need your word first\n",
      "1. **Which side of LP-E008 Lishan and Palantine sit on (ADQ-92).**",
      "   - Canon's plate table puts Lishan in the WEST half and Palantine in the EAST half, with the Riftlands.",
      "   - R35 (\"the Lishan continent subducting west under Palantine\"), registry CB-01 (\"west-dipping; Lishan descending\") "
      "and your R87-3 (front on the Lishan side = east) only work if **Lishan is EAST of the suture and Palantine WEST**.",
      "   - One of the two must yield. If the canon table stands, the slab dips EAST and the front faces WEST.",
      "2. **Kethara's cordillera is on the WEST coast of the new map (ADQ-93).**",
      "   - Canon B3 (\"the long north–south cordillera down Kethara's east coast\", Ostral subducting west) was read from the old map.",
      "   - KE-R04 runs down the drawn WEST side, so the proposal puts the trench WEST.",
      "3. **KE-R04 holds the world's highest envelope (8,424 m, the illiriac ceiling) but reads as an arc (ADQ-93).**",
      "   - Canon's rule makes collision sutures the tallest ranges.",
      "   - Either keep the envelope and accept an Andes-like arc as the highest range (the Andes are Earth's second-highest belt), "
      "or read KE-R04 as a collision with an accreted western terrane (KE-R01–R03 are offshore island ranges parallel to it).\n"]
for s in ["lp", "kethara", "karas_guran", "arisca_ulthwain", "alturasia", "ela_tarem", "kal_ushar", "kal_torith", "maris", "sironia", "polnaria"]:
    rows = [r for r in p["ranges"] if r["sheet"] == s]
    L.append(f"## {names[s]} ({len(rows)} ranges)\n")
    L.append("| range | now | proposed | front faces | confidence | alternatives | size (km) / envelope | reasoning |")
    L.append("|---|---|---|---|---|---|---|---|")
    for r in rows:
        env = f"{round(r['envelope_m'])} m" if r["envelope_m"] else "—"
        L.append(f"| **{r['atlas_id']}** | {r['now']} | **{r['proposed']}** | {compass(r['front_bearing_deg'])} | {r['confidence']} | "
                 f"{r['alternatives']} | {r['length_km']}×{r['width_km']} / {env} | {r['reasoning']} |")
    L.append("")
L += ["## What the ruling changes downstream\n",
      "- **Stage C** takes each range's family from your ruling (a range-level override by atlas id), not from the district block.",
      "- **The volcanic arc islands** (LP-R08, R09, R12) need a volcanic recipe: authored cones and radial drainage, as Titha will "
      "get at Stage H. They have no range recipe.",
      "- **The Stage D sweep calibrates families, not assignments.** Its windows (LP-E008 himalayan, LP alpine, LP fjordland, Ela "
      "Tarëm alpine) stay valid under any ruling.",
      "- **The 1,000+ lone mountains and the hills** take the family of their nearest range, as now.\n",
      "## Ranges without pixels\n",
      "Eight very thin circled ranges (0.1–0.2 stamps wide) hold no range-class pixels:",
      "- LP-R10 and LP-R13;",
      "- ET-R02 and ET-R05;",
      "- AU-R05;",
      "- KU-R01 and KU-R02;",
      "- PO-R02.",
      "\nTheir ink went to lones or hills under R7 and R10. They are listed so the numbering stays stable.\n"]
(ROOT / "CEAROI_S12_RANGE_ATLAS_2026-09-24.md").write_text("\n".join(L), encoding="utf-8")
q = ROOT / "AUTHOR_DECISION_QUEUE.md"
t = q.read_text(encoding="utf-8")
add = """### Open for S12, batch 9 (`CEAROI_S12_RANGE_ATLAS_2026-09-24.md`; plates `Review/overlays and ai output/S12_range_atlas/`)

| ID | question | options (recommended first) | doc |
|---|---|---|---|
| ADQ-91 | **The mountain type and front side of each of the 48 numbered ranges.** Today 23 of 48 are himalayan (79% of range area); the proposal has 4 (19%), with 9 cordilleras on ocean-facing margins, 3 volcanic arcs (Grand Fain, Murtal, Sana Ger), 2 rift shoulders beside the Karas Guran Riftlands, 7 old glaciated belts on the northern shields, 1 dissected ancient upland and 21 alpine belts. | (a) **accept the table, with corrections by range id** (e.g. "KG-R01 alpine", "AL-R05 front west") — *recommended*; (b) accept by sheet; (c) go through it range by range | atlas |
| ADQ-92 | **Which side of LP-E008 Lishan and Palantine sit on.** R35, CB-01 and R87-3 need Lishan EAST of the suture; the canon plate table has Lishan WEST. | (a) **Lishan east, Palantine west** — *recommended: it matches your R35 wording and R87-3; the canon plate table is an old-map back-derivation (R47)*; (b) keep the canon plate table and flip the dip (front WEST) | atlas flag 1 |
| ADQ-93 | **Kethara: the west-coast cordillera and the world's highest envelope.** KE-R04 runs down the drawn WEST coast (canon B3 said east, old map) and carries the 8,424 m envelope. | (a) **Andean arc on the WEST margin, envelope kept** — *recommended: the Andes are Earth's second-highest belt*; (b) collision with an accreted western terrane (KE-R01–R03), which keeps "the tallest ranges are collisions" | atlas flags 2–3 |

"""
t = t.replace("### Open for S12, batch 8", add + "### Open for S12, batch 8", 1)
q.write_text(t, encoding="utf-8")
print("atlas doc + ADQ-91..93 written")
