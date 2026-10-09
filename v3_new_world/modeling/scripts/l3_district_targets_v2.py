#!/usr/bin/env python3
"""
l3_district_targets_v2.py -- v1 + honest labels: v1 looked up each raster instance's record by `v6_instance`, which does
not match the raster instance numbering on every sheet (LP-E041 was labelled D15 while its raster class was D13). v2
labels every row by the RASTER (sheet, instance number, class code) -- the geometry that the carve consumes -- and quotes
the record id/class only when the record's class agrees with the raster's. Everything else is v1 (R82-2).
"""
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_carve_families_v2 as FAM       # noqa: E402
import cearoi_climate_loader_v1 as CL        # noqa: E402
import cearoi_districts_loader_v1 as DL      # noqa: E402
import cearoi_sheet_geom_v2 as SG            # noqa: E402
import l3_district_targets_v1 as V1          # noqa: E402  (ASK_RULES, FAM_COL, SLUGS, fonts)

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
PUB = PROJECT / "Review/overlays and ai output/S11_carve_pilot"
BLOCK = 96
D_OF = {1: "D01", 2: "D04", 3: "D05", 4: "D07", 5: "D08", 6: "D09", 7: "D13", 8: "D15", 9: "D16", 10: "D02", 11: "D03",
        12: "D11", 13: "D12", 14: "D14", 15: "D17", 16: "D06"}


def main():
    OUT = RF / "district_targets_20260924_v2"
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
    fam_names = list(FAM.FAMILIES)
    for slug in V1.SLUGS:
        dl = DL.load_districts(slug, purpose="terrain")
        d, inst, glac = dl["district"], dl["instance"], dl["glacial"]
        recs_by_class = {}
        for r in dl["report"]["instances"]:
            recs_by_class.setdefault(r.get("class_id"), []).append(r)
        g = SG.sheet_geom(slug)
        rr, cc = np.nonzero(d > 0)
        lat, lon = g.latlon(rr * BLOCK + 48.0, cc * BLOCK + 48.0)
        ci = np.clip(((90.0 - lat) / (180.0 / Hc)).astype(int), 0, Hc - 1)
        cj = (np.floor(lon / (360.0 / Wc)).astype(int)) % Wc
        kcode = code[ci, cj]; pmm = Pann[ci, cj]
        fam_blk = np.zeros(d.shape, np.int16); ask_blk = np.zeros(d.shape, bool)
        sheet_rows = []
        for iid in np.unique(inst[d > 0]):
            m = (inst == iid) & (d > 0)
            sel = m[rr, cc]
            if not sel.any():
                continue
            cls_code = int(np.bincount(d[m]).argmax()); cls_id = D_OF.get(cls_code, "?")
            rec = FAM.recipe_for(cls_code); fam = rec["family"]
            kc = kcode[sel]; kc = kc[kc > 0]
            if kc.size:
                mode = int(np.bincount(kc).argmax()); kname = inv.get(mode, "?"); share = float((kc == mode).mean())
                groups = np.array([inv.get(int(c), "?")[0] for c in kc]); ug, uc = np.unique(groups, return_counts=True); grp = str(ug[np.argmax(uc)])
            else:
                kname, share, grp = "n/a", 0.0, "?"
            pm = float(np.nanmean(pmm[sel]))
            plain_override, dens = FAM.climate_flavour(grp, pm)
            fam_eff = plain_override if (cls_code in (6, 15) and plain_override) else fam
            ask = V1.ASK_RULES.get((cls_code, grp))
            gl = float(glac[m].mean()) if glac is not None else 0.0
            # record id only when a record of the SAME class has a matching block count (best-effort, never a guess)
            rec_id = None
            for r in recs_by_class.get(cls_id, []):
                if int(r.get("geometry", {}).get("n_blocks", -1)) == int(m.sum()):
                    rec_id = r.get("district_instance_id"); break
            row = dict(sheet=slug, instance=int(iid), label=f"{slug.upper()}-I{int(iid):03d}", record_id=rec_id,
                       class_code=cls_code, class_id=cls_id, family=fam_eff, family_geology=fam,
                       references=FAM.FAMILIES[fam_eff]["refs"], character=FAM.FAMILIES[fam_eff]["character"],
                       koppen_mode=kname, koppen_share=round(share, 2), koppen_group=grp, P_annual_mm_360Ed=round(pm, 0),
                       density_factor=dens, glacial_share=round(gl, 2), blocks=int(m.sum()),
                       recipe=dict(depth_m=rec["depth"], prerelief_m=rec["prerelief"], fabric_m=rec["fabric"], ridge_m=rec["ridge"], meander=rec["meander"]),
                       ASK=ask)
            rows.append(row); sheet_rows.append(row)
            fam_blk[m] = fam_names.index(fam_eff) + 1
            if ask:
                ask_blk[m] = True
        per_sheet[slug] = dict(instances=len(sheet_rows), ask=int(sum(1 for r in sheet_rows if r["ASK"])),
                               families={f: int(sum(1 for r in sheet_rows if r["family"] == f)) for f in fam_names if any(r["family"] == f for r in sheet_rows)})
        Hb, Wb = d.shape; s = 8
        img = np.full((Hb * s, Wb * s, 3), (236, 240, 246), np.uint8)
        for i, f in enumerate(fam_names):
            mm = np.kron(fam_blk == i + 1, np.ones((s, s), bool)); img[mm] = V1.FAM_COL.get(f, (120, 120, 120))
        hatch = np.kron(ask_blk, np.ones((s, s), bool)) & (((np.arange(Hb * s)[:, None] + np.arange(Wb * s)[None, :]) % 6) == 0)
        img[hatch] = (20, 20, 20)
        im = Image.new("RGB", (Wb * s + 400, max(Hb * s, 520) + 40), (248, 246, 240)); im.paste(Image.fromarray(img), (0, 40))
        dr = ImageDraw.Draw(im)
        dr.text((6, 8), f"{slug}: district detail targets v2 (R82-2) — family by raster class + climate; hatched = ASK ({per_sheet[slug]['ask']} of {per_sheet[slug]['instances']})", font=V1.F16, fill=(0, 0, 0))
        y = 48
        for f, n in per_sheet[slug]["families"].items():
            dr.rectangle([Wb * s + 12, y, Wb * s + 28, y + 12], fill=V1.FAM_COL.get(f, (120, 120, 120)))
            dr.text((Wb * s + 34, y - 1), f"{f} ({n}): {', '.join(FAM.FAMILIES[f]['refs'])}", font=V1.F12, fill=(0, 0, 0)); y += 18
        y += 8
        for r in [r for r in sheet_rows if r["ASK"]][:18]:
            dr.text((Wb * s + 12, y), f"ASK {r['label']} {r['class_id']} {r['koppen_mode']}: {r['ASK'][:64]}", font=V1.F12, fill=(150, 20, 20)); y += 15
        im.save(OUT / f"{slug}_district_targets_plate.png"); im.save(PUB / f"{slug}_district_targets_plate.png")
        print(f"{slug}: {len(sheet_rows)} instances, {per_sheet[slug]['ask']} ASK")
    out = dict(producer=Path(__file__).name, date=str(date.today()),
               authority="R82-2 (per-district targets from geology + Koppen + precipitation; ask where no reference informs); v2 labels by raster",
               inputs=dict(koppen=k7m, precip=p6m, districts="loader chain v10->v9->v8->v7, purpose terrain"),
               families=FAM.FAMILIES, class_recipe=FAM.CLASS_RECIPE, ask_rules={f"{k[0]}/{k[1]}": v for k, v in V1.ASK_RULES.items()},
               per_sheet=per_sheet, rows=rows)
    (OUT / "district_targets_v2.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    md = ["# District detail targets v2 (R82-2) — labels by raster (sheet-I<instance>), record id only where the class agrees", "",
          "| label | record | class | family | refs | Köppen (share) | P mm/360Ed | density | glacial | blocks | ASK |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['label']} | {r['record_id'] or ''} | {r['class_id']} | {r['family']} | {' '.join(r['references'])} | {r['koppen_mode']} ({r['koppen_share']}) | "
                  f"{r['P_annual_mm_360Ed']:.0f} | {r['density_factor']} | {r['glacial_share']} | {r['blocks']} | {r['ASK'] or ''} |")
    (OUT / "district_targets_v2.md").write_text("\n".join(md), encoding="utf-8")
    print(f"TARGETS_DONE {len(rows)} rows, ASK {sum(1 for r in rows if r['ASK'])}")


if __name__ == "__main__":
    main()
