"""Q3 confirmation gazetteer: the world-ocean islands, on the author's own
drawn map (S9, ADQ-24).

The author asked to "show me a gazetteer with these to confirm" — the two
bodies that are in the stitched world but absent from the island ledger, so
R41's naming round and the R42-2 hotspot answer never saw them.

The decisive evidence is not the model raster but the DRAWN SOURCE. The
world map (`Review/Cearoi reference images/Cëaroi New World Map flat no
grid.png`, 8192x3848, the R16 registration frame) maps exactly onto the
481x1024 world frame at 8x, so each body can be cropped from the author's
own art at full resolution. All six world-ocean bodies are shown at the SAME
geographic scale, the four ledgered ones beside the two unledgered ones, so
"is this a real island or a registration artifact" is a visual comparison
rather than an argument.

Each panel carries the gazetteer fields: proposed ID, position, area, the
distance of open water to the nearest sheet land, and the ledger/round-1
status. A fill-in table goes to AUTHOR_GAZETTEER_TABLES.md.
"""
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_metric_v1 as M

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
STITCH = RF / "world_stitch_20260921_v1"
ART = (PROJECT / "Review/Cearoi reference images"
       / "Cëaroi New World Map flat no grid.png")
MEAS = RF / "stage_a_measurements_20260921_v3.json"
PUB = PROJECT / "Review/overlays and ai output"
GAZ_TABLE = PROJECT / "AUTHOR_GAZETTEER_TABLES.md"
OUT = PUB / "world_islands_confirm_plate_v1.png"

WIN_DEG = 11.0        # same geographic window for every panel
ZOOM = 3
KM2_PER_SQMI = 2.589988
NEED = (214, 32, 96)
OKC = (60, 70, 80)
INK = (24, 28, 34)


def font(name, sz):
    for n in (name, "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(n, sz)
        except OSError:
            continue
    return ImageFont.load_default()


def main():
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    Image.MAX_IMAGE_PIXELS = None
    art = Image.open(ART).convert("RGB")
    AW, AH = art.size

    z = np.load(STITCH / "world_stitch_v1.npz", allow_pickle=False)
    land, owner = z["land"], z["owner"]
    H, W = land.shape
    assert AW == W * 8 and AH == H * 8, (AW, AH, W, H)   # the 8x relationship
    lat1, lon1 = M.world_latlon((H, W))
    LA = np.repeat(lat1[:, None], W, 1)
    LO = np.repeat(lon1[None, :], H, 0)
    edges = np.radians(M.WORLD_LAT_MAX
                       - np.arange(H + 1) * (2 * M.WORLD_LAT_MAX / H))
    row_km2 = ((M.RADIUS_KM ** 2) * np.radians(360.0 / W)
               * (np.sin(edges[:-1]) - np.sin(edges[1:])))

    meas = json.loads(MEAS.read_text(encoding="utf-8"))
    comps_meta = {(round(c["lat"], 1), round(c["lon"], 1)): c
                  for c in meas["world_only_reconciliation"]["components"]}

    lab, n = ndimage.label(land & (owner == 254), np.ones((3, 3), bool))
    bodies = []
    for i in range(1, n + 1):
        m = lab == i
        rows_ = m.sum(axis=1)
        bodies.append({
            "cells": int(m.sum()),
            "lat": float(LA[m].mean()), "lon": float(LO[m].mean()),
            "peak_m": float(z["elev"][m].max()),
            "km2": float((rows_ * row_km2).sum()),
        })
    for b in bodies:
        k = (round(b["lat"], 1), round(b["lon"], 1))
        c = comps_meta.get(k)
        if c is None:                       # nearest metadata match
            c = min(comps_meta.values(),
                    key=lambda c: (c["lat"] - b["lat"]) ** 2
                    + (c["lon"] - b["lon"]) ** 2)
        b["ledger_id"] = c["ledger_id"]
        b["in_ledger"] = c["in_island_ledger_world_only"]
        b["gap_km"] = c["gap_to_nearest_sheet_land_km"]
        b["nearest_sheet"] = c["nearest_sheet"]
        b["inv"] = c["in_20260918_inventory_as"]
    # unledgered first, then by size
    bodies.sort(key=lambda b: (b["in_ledger"], -b["cells"]))

    win_px_x = int(WIN_DEG / 360.0 * AW)
    win_px_y = int(WIN_DEG / (2 * M.WORLD_LAT_MAX) * AH)
    pw, ph = win_px_x * ZOOM, win_px_y * ZOOM
    cols = 3
    rows_n = (len(bodies) + cols - 1) // cols
    pad, hdr, cap = 18, 150, 96
    cw = pad + cols * (pw + pad)
    chh = hdr + rows_n * (ph + cap + pad) + 58
    canvas = Image.new("RGB", (cw, chh), (250, 248, 243))
    d = ImageDraw.Draw(canvas)
    f_t = font("arialbd.ttf", 27)
    f_h = font("arial.ttf", 16)
    f_l = font("arialbd.ttf", 19)
    f_s = font("arial.ttf", 15)

    table = []
    for k, b in enumerate(bodies):
        r, c = divmod(k, cols)
        px = pad + c * (pw + pad)
        py = hdr + r * (ph + cap + pad)
        cx = (b["lon"] % 360.0) / 360.0 * AW
        cy = (M.WORLD_LAT_MAX - b["lat"]) / (2 * M.WORLD_LAT_MAX) * AH
        x0 = int(cx - win_px_x / 2)
        y0 = max(0, min(AH - win_px_y, int(cy - win_px_y / 2)))
        crop = art.crop((x0, y0, x0 + win_px_x, y0 + win_px_y))
        canvas.paste(crop.resize((pw, ph), Image.LANCZOS), (px, py))
        col = OKC if b["in_ledger"] else NEED
        d.rectangle([px - 2, py - 2, px + pw + 2, py + ph + 2],
                    outline=col, width=4 if not b["in_ledger"] else 2)
        # crosshair on the body itself
        d.line([(px + pw / 2 - 16, py + ph / 2), (px + pw / 2 - 5, py + ph / 2)],
               col, 2)
        d.line([(px + pw / 2 + 5, py + ph / 2), (px + pw / 2 + 16, py + ph / 2)],
               col, 2)

        ident = b["ledger_id"] or ("UNLEDGERED-A" if b["cells"] > 100
                                   else "UNLEDGERED-B")
        name = "Titha" if b["peak_m"] > 6000 else ""
        ty = py + ph + 6
        d.text((px, ty), f"{ident}" + (f" — {name}" if name else ""),
               font=f_l, fill=col)
        sqmi = b["km2"] / KM2_PER_SQMI
        d.text((px, ty + 22),
               f"{b['lat']:+.2f}°, {b['lon']:.2f}°E · {b['cells']} cells · "
               f"~{sqmi:,.0f} sq mi", font=f_s, fill=(60, 66, 74))
        d.text((px, ty + 40),
               f"{b['gap_km']:,.0f} km open water to {b['nearest_sheet']}"
               + (f" · peak {b['peak_m']:,.0f} m" if b["peak_m"] > 200 else ""),
               font=f_s, fill=(60, 66, 74))
        d.text((px, ty + 58),
               ("in the ledger (R41 round 1 saw it)" if b["in_ledger"]
                else f"NOT in the ledger — 2026-09-18 diagnostic filed it as "
                     f"'{b['inv']}'"),
               font=f_s, fill=(110, 116, 124) if b["in_ledger"] else NEED)
        if not b["in_ledger"]:
            table.append((ident, b["lat"], b["lon"], b["cells"], sqmi,
                          b["gap_km"], b["nearest_sheet"]))

    d.text((pad, 14), "Cëaroi — WORLD-OCEAN ISLANDS, on your own drawn map "
           "(ADQ-24 confirmation)", font=f_t, fill=INK)
    d.text((pad, 50),
           f"Crops from `{ART.name}` (8192×3848 — the R16 registration frame, "
           f"which maps onto the 481×1024 world frame at exactly 8×). Every "
           f"panel is the SAME {WIN_DEG:.0f}° window at ×{ZOOM} — so size and "
           f"isolation compare directly.",
           font=f_h, fill=(60, 66, 74))
    d.text((pad, 74),
           "RED = in the stitched world but absent from the island ledger, so "
           "R41 naming and the R42-2 hotspot answer never saw it. GREY = the "
           "four ledgered W-ISL bodies, shown for comparison.",
           font=f_h, fill=(60, 66, 74))
    d.text((pad, 98),
           "The question: are the two red bodies real drawn islands (then "
           "they need chain / name / geology, and the 192-cell one is the "
           "world's 2nd-largest standalone island), or coastline artifacts "
           "to drop?",
           font=f_h, fill=INK)
    d.text((pad, 122),
           "Note the comparison: W-ISL-03 and W-ISL-04 are 11 cells and ARE "
           "ledgered; UNLEDGERED-A is 192 cells — 17× larger — and is not.",
           font=f_h, fill=NEED)
    d.text((pad, chh - 44),
           "Evidence: rf1/stage_a_measurements_20260921_v3.json · "
           "rf1/world_stitch_20260921_v1/ · "
           "rf1/c1/refit_drymatched_20260918/world_only_inventory.json",
           font=f_s, fill=(110, 116, 124))
    d.text((pad, chh - 26),
           "Dossier §C3 · ADQ-24 in AUTHOR_DECISION_QUEUE.md",
           font=f_s, fill=(110, 116, 124))

    PUB.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT)

    lines = ["", f"#### World-ocean islands — ADQ-24 confirmation "
             f"({date.today()})", "",
             f"Plate: `Review/overlays and ai output/{OUT.name}`. The two rows "
             "below are in the stitched world but absent from "
             "`island_ledger_20260920_v1.json`, so they were never on the "
             "round-1 table. Confirm real / not real; if real, fill in chain, "
             "name and geology.", "",
             "| proposed ID | lat | lon | cells | ~sq mi | open water to "
             "nearest land | real? | chain/group | name | geology |",
             "|---|---:|---:|---:|---:|---|---|---|---|---|"]
    for (i, la, lo, ce, sq, gap, ns) in table:
        lines.append(f"| {i} | {la:+.2f}° | {lo:.2f}°E | {ce} | {sq:,.0f} | "
                     f"{gap:,.0f} km to {ns} |  |  |  |  |")
    with open(GAZ_TABLE, "a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"published {OUT.name} ({canvas.size[0]}x{canvas.size[1]}), "
          f"{len(bodies)} bodies, {len(table)} needing confirmation")
    for b in bodies:
        print(f"  {b['ledger_id'] or 'UNLEDGERED':12s} {b['cells']:4d} cells "
              f"{b['km2']/KM2_PER_SQMI:9,.0f} sq mi  gap {b['gap_km']:7,.0f} km"
              f"  ledger={b['in_ledger']}  inv={b['inv']}")


if __name__ == "__main__":
    main()
