"""step3_build_summary.py -- writes ENDORHEIC_DECISION_SUMMARY.md (one page) from
candidates_by_continent.json. Run after step1 (and step2, for the plate filenames)."""
import json

import endo_lib as L

DISPLAY_NAME = {
    "ela_tarem": "Ela Tarëm", "alturasia": "Alturëasia", "kal_torith": "Kal Torith",
    "kal_ushar": "Kal Ushar", "karas_guran": "Karas Guran", "kethara": "Kethara",
    "maris": "Maris", "polnaria": "Polnaria", "sironia": "Sironia",
    "lp": "Lishan / Palantine", "arisca_ulthwain": "Ulthwain / Arisca",
}


def short_rec(c):
    if c["recommendation_basin_id"] is not None:
        rec = next(b for b in c["basins"] if b["basin_id"] == c["recommendation_basin_id"])
        return f"KEEP {rec['index']} (id {rec['basin_id']}, {rec['area_km2']:,.0f} km²)"
    if c["altb_slot_prefilled"]:
        return "NONE (slot already filled by R124-2 / ALTB)"
    return "NONE [PROPOSED]"


def main():
    cbc = json.load(open(L.WORKDIR / "candidates_by_continent.json", encoding="utf-8"))
    conts = cbc["continents"]

    lines = []
    lines.append("# R117-9 Endorheic-Slot Decision Summary")
    lines.append("")
    lines.append("Built by the scoped S13 builder (candidate plates + CSV only; the integrator")
    lines.append("reviews, the author decides). Plan `CEAROI_S13_FINAL_TERRAIN_PLAN_2026-10-03.md`")
    lines.append("r2 §2.1 H3; rulings R117-9 (the rule) and R126 (the continent splits used here).")
    lines.append("")
    lines.append("## The rule (R117-9, RULING)")
    lines.append("")
    lines.append("Every closed mountain basin over 1,000 km² gets a designed outlet valley, EXCEPT")
    lines.append("at most ONE large basin per CONTINENT may stay endorheic with balanced")
    lines.append("inflow/evaporation. The author picks the kept basin (or none) per continent --")
    lines.append("nothing below is a ruling; every recommendation is [PROPOSED] only.")
    lines.append("")
    lines.append("## Reading guide")
    lines.append("")
    lines.append("- One decision plate per sheet (11 PNGs; `farhold_group` has zero mountain-enclosed")
    lines.append("  basins ≥ 1,000 km² and is skipped, per the brief).")
    lines.append("- Each basin is labelled Cn = its volume rank within ITS continent (largest = C1).")
    lines.append("  On the two split sheets (LP, Ulthwain/Arisca-Ulthwain) the plate prefixes the")
    lines.append("  label with the continent's initial (L/P, U/A) so two basins don't both read \"C1\";")
    lines.append("  the CSV keeps the plain Cn form the brief specifies.")
    lines.append("- Exempt basins (hatched, slate-blue) are NOT open candidates for this decision:")
    lines.append("  Alturasia's ALTB (R124-2 low basin) and LP's 5 Riftlands sub-basins (Palantine")
    lines.append("  side only -- `integrity_basins==1` over the full footprint in every case found).")
    lines.append("- `proposed_recommendation` in the CSV: `KEEP` (this is the one basin the mechanical")
    lines.append("  rule below would keep), `open outlet` (give it a designed outlet valley), or")
    lines.append("  `n/a (exempt)` (already settled, not part of this decision).")
    lines.append("- **Recommendation rule [PROPOSED]:** per continent, recommend the largest-volume")
    lines.append("  NON-EXEMPT basin as the natural keep-candidate; recommend NONE where that basin's")
    lines.append("  AREA is under 2,000 km² (small enough to open cheaply). Alturasia is reported, not")
    lines.append("  recommended: its one slot is already settled by R124-2 (ALTB/basin 2610, which is")
    lines.append("  also incidentally that continent's largest basin by volume).")
    lines.append("- **Water balance column: SKIPPED for all 14 continents.** See § below.")
    lines.append("")
    lines.append("## The 14 continents")
    lines.append("")
    lines.append("| Continent | Sheet | Basins ≥ 1,000 km² | Exempt | [PROPOSED] recommendation |")
    lines.append("|---|---|---:|---:|---|")
    for c in conts:
        n = len(c["basins"])
        nex = sum(1 for b in c["basins"] if b["exempt"])
        lines.append(f"| {c['name']} | {c['sheet']} | {n} | {nex} | {short_rec(c)} |")
    lines.append("")
    lines.append("Farhold (sheet `farhold_group`): 0 basins ≥ 1,000 km² -- no plate, no row needed.")
    lines.append("")
    lines.append("## Water balance: why it was skipped")
    lines.append("")
    lines.append(cbc["water_balance_note"])
    lines.append("")
    lines.append("## Exempt-basin detail")
    lines.append("")
    lines.append(f"- **Alturasia / ALTB:** basin id {cbc['altb_id']} overlaps the R124-2 low-basin mask")
    lines.append(f"  over {cbc['altb_overlap_px']:,} of its {cbc['altb_basin_px']:,} footprint pixels")
    lines.append("  (~66%); it is also Alturasia's largest basin by volume, so the mechanical rule")
    lines.append("  would have picked it anyway -- R124-2 just means that pick is already settled, not")
    lines.append("  open for this decision.")
    lines.append("- **LP / Riftlands sub-basins (Palantine only):** 5 basins are wholly (100% of")
    lines.append("  footprint) inside `integrity_basins==1` (the drainage-integrity producer's own code")
    lines.append("  for \"Riftlands sub-basin\", confirmed by reading `l3_drainage_integrity_v4.py`, not")
    lines.append("  guessed): ids " + ", ".join(sorted(cbc["lp_riftlands_exempt"], key=int)) + ".")
    lines.append("  No separate Sil-crater mask exists in `rf1/`; the project's own code treats Sil")
    lines.append("  craters as windows INTO the Riftlands aquifer system (R80-2), so this Riftlands flag")
    lines.append("  is read as covering the crater exemption too -- flagged here as an assumption, not")
    lines.append("  verified against an independent crater layer.")
    lines.append("")
    lines.append("## Files in this delivery")
    lines.append("")
    lines.append("- `endorheic_candidates.csv` -- one row per basin (239 rows, 14 continents).")
    lines.append("- `candidates_by_continent.json` -- the same data grouped by continent (feeds the plates).")
    lines.append("- `<slug>_endorheic_decision_plate.png` -- 11 plates (one per sheet).")
    lines.append("- This file.")
    lines.append("")

    out = L.WORKDIR / "ENDORHEIC_DECISION_SUMMARY.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
