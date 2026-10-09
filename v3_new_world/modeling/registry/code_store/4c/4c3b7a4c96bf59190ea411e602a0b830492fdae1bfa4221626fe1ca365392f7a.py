#!/usr/bin/env python3
"""
l3_district_targets_v1.py -- R82-2: the per-district DETAIL TARGET assignment for the carve, proposed from the geology
(districts v10 chain: class + structure + glacial flag) and the climate (L7 Koppen p2c, L6 precipitation p2c), for the
author's correction (the R22 / R29-1 plate-and-reply pattern). "Ask if no concrete reference informs district choice":
rows whose class-climate pairing has no reference in the folder are flagged ASK.

Per district instance: class -> family (cearoi_carve_families_v1) -> prime references; the Koppen class mode and group
over the instance's blocks (block centre -> climate cell); the mean annual precipitation; the climate flavour (plains:
humid / dry override; drainage-density factor); the glacial flag; the ASK flag with its reason.

Outputs: rf1/district_targets_20260924_v1/district_targets_v1.json (+ .md table), one plate per sheet (blocks coloured
by family, ASK rows hatched) copied to Review/overlays and ai output/S11_carve_pilot/.
"""
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_carve_families_v1 as FAM       # noqa: E402
import cearoi_climate_loader_v1 as CL        # noqa: E402
import cearoi_districts_loader_v1 as DL      # noqa: E402
import cearoi_sheet_geom_v2 as SG            # noqa: E402

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
PUB = PROJECT / "Review/overlays and ai output/S11_carve_pilot"
BLOCK = 96
SLUGS = ["lp", "ela_tarem", "alturasia", "arisca_ulthwain", "kal_torith", "kal_ushar", "karas_guran", "kethara", "maris",
         "sironia", "polnaria"]
F12 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 12)
F16 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 16)
FAM_COL = {
    "alpine": (140, 90, 60), "himalayan": (110, 60, 50), "cordillera": (150, 110, 45), "trellis": (185, 125, 75),
    "dissected": (196, 168, 120), "plateau": (220, 170, 90), "basin_range": (175, 130, 110), "rift": (150, 60, 130),
    "plain_humid": (150, 200, 130), "plain_dry": (222, 210, 150), "lake_lowland": (110, 170, 200),
    "shield_lakes": (60, 150, 150), "fjord": (90, 130, 170), "rocky_coast": (150, 150, 130), "river_mouth": (120, 190, 190),
    "piedmont": (214, 194, 150), "intermontane": (170, 196, 160), "volcanic": (90, 40, 40), "island_highland": (120, 100, 80),
}
ASK_RULES = {   # (class code, koppen group) -> reason
    (4, "B"): "dry rift corridor: the folder's rift reference (R02) is the humid East-African form",
    (7, "A"): "lake-rich lowland in a tropical climate: the references (R26/R29) are glacial",
    (7, "B"): "lake-rich lowland in an arid climate: no reference (playas/salt pans?)",
    (14, "A"): "highland lake system in a tropical climate: the references are glacial shields",
    (14, "B"): "highland lake system in an arid climate: no reference",
    (8, "A"): "fjord coast in a tropical climate: fjords need a glacial history",
    (8, "B"): "fjord coast in an arid climate: fjords need a glacial history",
    (6, "E"): "polar plain: tundra veining, no reference in the folder",
    (16, "A"): "basin-and-range in a humid tropical climate: the reference (R31) is semi-arid",
    (2, "B"): "folded trellis in an arid climate: the reference (R32) is humid; ridge fabric holds, drainage density falls",
}


def main():
    OUT = RF / "district_targets_20260924_v1"
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    OUT.mkdir(parents=True); PUB.mkdir(exist_ok=True)
    FZ = RF / "climate_stage_freeze_20260924_exp_p2c_f7.json"
    K7, k7m = CL.load("koppen", purpose="experiment", freeze_path=FZ, expect_keys=["code", "legend", "lat"])
    P6, p6m = CL.load("precip", purpose="experiment", freeze_path=FZ, expect_keys=["P_rate_annual", "lat"])
    legend = json.loads(str(K7["legend"])); inv = {v: k for k, v in legend.items()}
    code, Pann = K7["code"], P6["P_rate_annual"].astype(float)
    Hc, Wc = code.shape
    rows, per_sheet = [], {}
    for slug in SLUGS:
        dl = DL.load_districts(slug, purpose="terrain")
        d, inst, glac = dl["district"], dl["instance"], dl["glacial"]
        recs = {r.get("v6_instance"): r for r in dl["report"]["instances"]}
        g = SG.sheet_geom(slug)
        rr, cc = np.nonzero(d > 0)
        lat, lon = g.latlon(rr * BLOCK + 48.0, cc * BLOCK + 48.0)
        ci = np.clip(((90.0 - lat) / (180.0 / Hc)).astype(int), 0, Hc - 1)
        cj = (np.floor(lon / (360.0 / Wc)).astype(int)) % Wc
        kcode = code[ci, cj]; pmm = Pann[ci, cj]
        fam_blk = np.zeros(d.shape, np.int16)     # family index per block for the plate
        fam_names = list(FAM.FAMILIES)
        ask_blk = np.zeros(d.shape, bool)
        sheet_rows = []
        for iid in np.unique(inst[d > 0]):
            m = (inst == iid) & (d > 0)
            sel = m[rr, cc]
            if not sel.any():
                continue
            cls_code = int(np.bincount(d[m]).argmax())
            rec = FAM.recipe_for(cls_code); fam = rec["family"]
            kc = kcode[sel]; kc = kc[kc > 0]
            if kc.size:
                mode = int(np.bincount(kc).argmax()); kname = inv.get(mode, "?"); share = float((kc == mode).mean())
                groups = np.array([inv.get(int(c), "?")[0] for c in kc]); grp = str(np.unique(groups)[np.argmax(np.unique(groups, return_counts=True)[1])])
            else:
                kname, share, grp = "n/a", 0.0, "?"
            pm = float(np.nanmean(pmm[sel])) if sel.any() else float("nan")
            plain_override, dens = FAM.climate_flavour(grp, pm)
            fam_eff = plain_override if (cls_code in (6, 15) and plain_override) else fam
            ask = ASK_RULES.get((cls_code, grp))
            gl = float(glac[m].mean()) if glac is not None else 0.0
            r = recs.get(int(iid), {})
            row = dict(sheet=slug, instance=int(iid), district_instance_id=r.get("district_instance_id", f"{slug.upper()}-E{int(iid):03d}"),
                       class_code=cls_code, class_id=r.get("class_id", ""), family=fam_eff, family_geology=fam,
                       references=FAM.FAMILIES[fam_eff]["refs"], character=FAM.FAMILIES[fam_eff]["character"],
                       koppen_mode=kname, koppen_share=round(share, 2), koppen_group=grp, P_annual_mm_360Ed=round(pm, 0),
                       density_factor=dens, glacial_share=round(gl, 2), blocks=int(m.sum()),
                       structure_theta=(lambda st: (st.get("fabric").get("theta_native_deg") if isinstance(st, dict) and isinstance(st.get("fabric"), dict) else None))(r.get("structure")),
                       recipe=dict(depth_m=rec["depth"], prerelief_m=rec["prerelief"], fabric_m=rec["fabric"], ridge_m=rec["ridge"], meander=rec["meander"]),
                       ASK=ask)
            rows.append(row); sheet_rows.append(row)
            fam_blk[m] = fam_names.index(fam_eff) + 1
            if ask:
                ask_blk[m] = True
        per_sheet[slug] = dict(instances=len(sheet_rows), ask=int(sum(1 for r in sheet_rows if r["ASK"])),
                               families={f: int(sum(1 for r in sheet_rows if r["family"] == f)) for f in fam_names if any(r["family"] == f for r in sheet_rows)})
        # plate
        Hb, Wb = d.shape; s = 8
        img = np.full((Hb * s, Wb * s, 3), (236, 240, 246), np.uint8)
        for i, f in enumerate(fam_names):
            col = FAM_COL.get(f, (120, 120, 120))
            mm = np.kron(fam_blk == i + 1, np.ones((s, s), bool))
            img[mm] = col
        hatch = np.kron(ask_blk, np.ones((s, s), bool)) & (((np.arange(Hb * s)[:, None] + np.arange(Wb * s)[None, :]) % 6) == 0)
        img[hatch] = (20, 20, 20)
        im = Image.new("RGB", (Wb * s + 360, max(Hb * s, 520) + 40), (248, 246, 240))
        im.paste(Image.fromarray(img), (0, 40))
        dr = ImageDraw.Draw(im)
        dr.text((6, 8), f"{slug}: district detail targets (R82-2) — family by class + climate; hatched = ASK ({per_sheet[slug]['ask']} of {per_sheet[slug]['instances']})", font=F16, fill=(0, 0, 0))
        y = 48
        for f, n in per_sheet[slug]["families"].items():
            dr.rectangle([Wb * s + 12, y, Wb * s + 28, y + 12], fill=FAM_COL.get(f, (120, 120, 120)))
            dr.text((Wb * s + 34, y - 1), f"{f} ({n}): {', '.join(FAM.FAMILIES[f]['refs'])}", font=F12, fill=(0, 0, 0)); y += 18
        y += 8
        for r in [r for r in sheet_rows if r["ASK"]][:18]:
            dr.text((Wb * s + 12, y), f"ASK {r['district_instance_id']} {r['class_id']} {r['koppen_mode']}: {r['ASK'][:60]}", font=F12, fill=(150, 20, 20)); y += 15
        im.save(OUT / f"{slug}_district_targets_plate.png"); im.save(PUB / f"{slug}_district_targets_plate.png")
        print(f"{slug}: {len(sheet_rows)} instances, {per_sheet[slug]['ask']} ASK, families {per_sheet[slug]['families']}")
    out = dict(producer=Path(__file__).name, date=str(date.today()),
               authority="R82-2 (per-district targets from geology + Koppen + precipitation; ask where no reference informs)",
               inputs=dict(koppen=k7m, precip=p6m, districts="loader chain v10->v9->v8->v7, purpose terrain"),
               families=FAM.FAMILIES, class_recipe=FAM.CLASS_RECIPE, ask_rules={f"{k[0]}/{k[1]}": v for k, v in ASK_RULES.items()},
               per_sheet=per_sheet, rows=rows)
    (OUT / "district_targets_v1.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    md = ["# District detail targets v1 (R82-2)", "", "| sheet | instance | class | family | refs | Köppen (share) | P mm/360Ed | density | glacial | ASK |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['sheet']} | {r['district_instance_id']} | {r['class_id'] or r['class_code']} | {r['family']} | {' '.join(r['references'])} | "
                  f"{r['koppen_mode']} ({r['koppen_share']}) | {r['P_annual_mm_360Ed']:.0f} | {r['density_factor']} | {r['glacial_share']} | {r['ASK'] or ''} |")
    (OUT / "district_targets_v1.md").write_text("\n".join(md), encoding="utf-8")
    print(f"TARGETS_DONE {len(rows)} rows, ASK {sum(1 for r in rows if r['ASK'])}")


if __name__ == "__main__":
    main()
