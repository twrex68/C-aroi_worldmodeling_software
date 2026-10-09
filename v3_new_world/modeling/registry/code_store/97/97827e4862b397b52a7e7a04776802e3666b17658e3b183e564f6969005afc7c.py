"""Island IDENTIFICATION zoom plates v2 (author request 2026-09-21).

R41 closed naming round 1 and left the rest open: 416 of 462 gazetteer rows
are still unnamed, 60 carry no group/chain, and 451 carry no geology. The
author asked for zoomed gazetteers of the islands that need identification
"by chain, name and geology ... expanded so it shows surrounding islands or
the nearest continent."

Each plate is a native-resolution regional close-up carrying:
  * every island needing identification, boxed and labelled with its ISL
    number, its area, and its authored group where R41 already gave one;
  * the ALREADY-NAMED islands in the same waters, drawn in grey with their
    names, so the author can extend a known group rather than invent one;
  * the mainland coast wherever it falls in the frame -- panels are grown to
    reach it when the cluster sits near shore, and when it does not, the
    header states the bearing and distance to the nearest continent.

Panels are data-driven: island centroids are split recursively at their
median coordinate until every panel holds at most MAX_PER_PLATE, so each
plate stays legible without a hand-drawn region list.

A fill-in table per plate is appended to AUTHOR_GAZETTEER_TABLES.md with
blank chain / name / geology columns, IDs matching the plates and the
gazetteer CSV.

v2 supersedes v1 (preserved), whose own render showed three defects:
labels collided wherever islands sat close together, boxes at the frame
edge were clipped, and the crop-growth rule zoomed some panels out to x0.29
to reach the mainland -- at which point a 10 sq mi island is a dot. v2 adds
occupancy-based label placement, clamps every box and label into the frame,
and caps growth at MIN_SCALE; where the mainland is then still out of
frame, the header states the bearing and distance to it, which is what v1's
docstring promised but did not implement.

Inputs (frozen): island_gazetteer_authored_v1.json, island_ledger_
20260920_v1.json, the final per-sheet heights, partition v3/v4.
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
import cearoi_native_geom_v1 as G
import cearoi_render_v1 as RD

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
PUB = PROJECT / "Review/overlays and ai output"
OUTD = RF / "island_idplates_20260921_v2"
GAZ_TABLE = PROJECT / "AUTHOR_GAZETTEER_TABLES.md"

MAX_PER_PLATE = 22
PAD_PX = 220                 # context margin around a cluster
MAX_SIDE = 1700              # output long edge
MIN_SCALE = 0.42             # below this a small island is a dot
SLUGS = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith",
         "kal_ushar", "karas_guran", "kethara", "lp", "maris", "polnaria",
         "sironia"]
NAME = dict(alturasia="Alturasia", arisca_ulthwain="Arisca Ulthwain",
            ela_tarem="Ela Tarëm", kal_torith="Kal Torith",
            kal_ushar="Kal Ushar", karas_guran="Karas Guran",
            kethara="Kethara", lp="Lishan & Palantine", maris="Maris",
            polnaria="Polnaria", sironia="Sironia")
NEED = (255, 62, 62)         # needs identification
KNOWN = (86, 92, 100)        # already named — context
INK = (22, 26, 32)


def font(path, sz):
    for n in (path, "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(n, sz)
        except OSError:
            continue
    return ImageFont.load_default()


def elev_path(slug):
    if slug == "lp":
        return RF / "heights_v15_20260921_v1/lp_elev_v15.npy"
    if slug == "ela_tarem":
        return RF / "heights_v14_20260921_v2/ela_tarem_elev_v14.npy"
    return RF / f"heights_v14_20260920_v1/{slug}_elev_v14.npy"


def part_path(slug):
    return RF / ("partition_20260920_v4" if slug == "polnaria"
                 else "partition_20260920_v3") / f"{slug}_partition.npz"


def unnamed(v):
    return v in (None, "", "Unnamed", "unnamed")


def split(members, cap):
    """Recursive median split on centroids until every group fits `cap`."""
    if len(members) <= cap:
        return [members]
    ys = np.array([m["_y"] for m in members])
    xs = np.array([m["_x"] for m in members])
    key = "_y" if np.ptp(ys) >= np.ptp(xs) else "_x"
    piv = float(np.median([m[key] for m in members]))
    a = [m for m in members if m[key] < piv]
    b = [m for m in members if m[key] >= piv]
    if not a or not b:                      # all equal — cut by order
        a, b = members[:len(members) // 2], members[len(members) // 2:]
    return split(a, cap) + split(b, cap)


def main():
    if OUTD.exists():
        raise SystemExit("REFUSED (S7-06 guard): output dir exists")
    OUTD.mkdir(parents=True)

    gaz = json.loads((RF / "island_gazetteer_authored_v1.json")
                     .read_text(encoding="utf-8"))
    led = json.loads((RF / "island_ledger_20260920_v1.json")
                     .read_text(encoding="utf-8"))["sheets"]
    rows = {r["id"]: r for r in gaz["islands"]}

    f_id = font("arialbd.ttf", 19)
    f_sm = font("arial.ttf", 14)
    f_tt = font("arialbd.ttf", 25)
    f_hd = font("arial.ttf", 16)

    table_lines = []
    n_plates = 0
    manifest = {"producer": "c1_island_idplates_v2.py",
                "date": str(date.today()),
                "authority": "author request 2026-09-21 (gazetteer round 2 "
                             "delivery); R41 left names/chains/geology open",
                "max_per_plate": MAX_PER_PLATE, "plates": []}

    for slug in SLUGS:
        sheet = led.get(slug)
        if not sheet or not sheet["islands"]:
            continue
        isl_all = sheet["islands"]
        todo = []
        for i in isl_all:
            r = rows.get(i["id"], {})
            need = (unnamed(r.get("name")) or unnamed(r.get("group"))
                    or unnamed(r.get("special_geology")))
            rec = dict(i)
            rec["_y"], rec["_x"] = i["centroid_yx"]
            rec["_row"] = r
            rec["_need"] = need
            todo.append(rec)
        need_list = [r for r in todo if r["_need"]]
        if not need_list:
            continue

        z = np.load(elev_path(slug), mmap_mode="r")
        pz = np.load(part_path(slug), allow_pickle=False)
        cls, lake = pz["cls"], pz["lake_id"]
        H, W = cls.shape
        land = pz["land_final"].astype(bool)
        step_km = M.KM_PER_DEG * 0.0 + 2.0      # native px ~2 km; relief only
        nt = (G.NativeTransform.from_json(
            RF / "c1/refit_drymatched_20260918" / slug /
            "candidate_transform.json") if slug != "polnaria" else None)
        dyk, dxk = nt.mean_step_km() if nt else (2.0, 2.0)
        lab_s, _ = ndimage.label(land, np.ones((3, 3), bool))
        sz = np.bincount(lab_s.ravel())
        sz[0] = 0
        main_mask = lab_s == int(sz.argmax())        # the sheet mainland

        for gi, group in enumerate(split(need_list, MAX_PER_PLATE), 1):
            gy = np.array([m["_y"] for m in group])
            gx = np.array([m["_x"] for m in group])
            y0 = max(0, int(min(gy.min(), min(m["bbox"][0] for m in group)))
                     - PAD_PX)
            y1 = min(H, int(max(gy.max(), max(m["bbox"][2] for m in group)))
                     + PAD_PX)
            x0 = max(0, int(min(gx.min(), min(m["bbox"][1] for m in group)))
                     - PAD_PX)
            x1 = min(W, int(max(gx.max(), max(m["bbox"][3] for m in group)))
                     + PAD_PX)
            # grow toward the mainland if none is in frame (context rule),
            # but never past the zoom at which a small island stops reading
            isl_px = sum(m["n_px"] for m in group)
            for _ in range(6):
                if land[y0:y1, x0:x1].sum() > 1.6 * isl_px:
                    break
                ny0 = max(0, y0 - (y1 - y0) // 3)
                ny1 = min(H, y1 + (y1 - y0) // 3)
                nx0 = max(0, x0 - (x1 - x0) // 3)
                nx1 = min(W, x1 + (x1 - x0) // 3)
                if MAX_SIDE / max(nx1 - nx0, ny1 - ny0) < MIN_SCALE:
                    break
                y0, y1, x0, x1 = ny0, ny1, nx0, nx1
            cw, ch = x1 - x0, y1 - y0
            sc = min(2.2, MAX_SIDE / max(cw, ch))
            far_txt = ""
            if land[y0:y1, x0:x1].sum() <= 1.6 * isl_px:
                ly, lx = np.nonzero(main_mask)
                if ly.size:
                    cy0, cx0 = (y0 + y1) / 2.0, (x0 + x1) / 2.0
                    dd = (ly - cy0) ** 2 + (lx - cx0) ** 2
                    k = int(np.argmin(dd))
                    dkm = float(np.sqrt(dd[k])) * 0.5 * (dyk + dxk)
                    ang = (np.degrees(np.arctan2(lx[k] - cx0,
                                                 -(ly[k] - cy0))) + 360) % 360
                    comp = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][
                        int((ang + 22.5) // 45) % 8]
                    far_txt = (f" | mainland out of frame: nearest "
                               f"{NAME[slug]} coast ~{dkm:,.0f} km {comp} "
                               f"(bearing {ang:.0f} deg)")
            img = RD.render(np.asarray(z[y0:y1, x0:x1]), step_km,
                            cls[y0:y1, x0:x1], lake[y0:y1, x0:x1])
            im = Image.fromarray(img).resize((max(1, int(cw * sc)),
                                              max(1, int(ch * sc))),
                                             Image.LANCZOS)
            dr = ImageDraw.Draw(im)

            taken = []

            def box(m, col, tag, sub_txt):
                b = m["bbox"]
                bx0, by0 = (b[1] - x0) * sc, (b[0] - y0) * sc
                bx1, by1 = (b[3] - x0) * sc, (b[2] - y0) * sc
                r = 4
                dr.rectangle([max(1, bx0 - r), max(1, by0 - r),
                              min(im.width - 2, bx1 + r),
                              min(im.height - 2, by1 + r)],
                             outline=col, width=3 if col == NEED else 2)
                tw = max(dr.textlength(tag, font=f_id),
                         dr.textlength(sub_txt, font=f_sm) if sub_txt else 0)
                th = 34 if sub_txt else 20

                def free(px, py):
                    return not any(px < ox + ow and ox < px + tw
                                   and py < oy + oh and oy < py + th
                                   for ox, oy, ow, oh in taken)

                px = py = None
                for cx_, cy_ in ((bx1 + 6, by0 - 2), (bx0 - tw - 6, by0 - 2),
                                 (bx0, by1 + 6), (bx0, by0 - th - 6)):
                    cx_ = min(max(2, cx_), im.width - tw - 3)
                    cy_ = min(max(2, cy_), im.height - th - 3)
                    if free(cx_, cy_):
                        px, py = cx_, cy_
                        break
                if px is None:
                    px = min(max(2, bx1 + 6), im.width - tw - 3)
                    py = min(max(2, by0 - 2), im.height - th - 3)
                    for _ in range(60):
                        if free(px, py):
                            break
                        py += th + 2
                        if py > im.height - th - 3:
                            py = 2
                            px = min(px + tw * 0.6, im.width - tw - 3)
                taken.append((px, py, tw, th))
                if (px - bx1) ** 2 + (py - by0) ** 2 > 3600:
                    dr.line([(bx1, by0), (px, py + 8)], col, 1)
                for dx, dy in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
                    dr.text((px + dx, py + dy), tag, font=f_id,
                            fill=(255, 255, 255))
                dr.text((px, py), tag, font=f_id, fill=col)
                if sub_txt:
                    dr.text((px + 1, py + 21), sub_txt, font=f_sm,
                            fill=(255, 255, 255))
                    dr.text((px, py + 20), sub_txt, font=f_sm, fill=col)

            # context: already-identified islands in frame
            ctx = 0
            for m in todo:
                if m["_need"]:
                    continue
                b = m["bbox"]
                if b[2] < y0 or b[0] > y1 or b[3] < x0 or b[1] > x1:
                    continue
                r = m["_row"]
                box(m, KNOWN, r.get("name") or "(named)",
                    r.get("group") or "")
                ctx += 1

            for m in group:
                r = m["_row"]
                tag = m["id"].split("-")[-1]
                bits = []
                if not unnamed(r.get("group")):
                    bits.append(r["group"])
                if r.get("rough_sqmi"):
                    bits.append(f"{float(r['rough_sqmi']):,.0f} sq mi")
                box(m, NEED, tag, " · ".join(bits))

            # header
            hdr = 132
            canvas = Image.new("RGB", (im.width, im.height + hdr),
                               (250, 248, 243))
            canvas.paste(im, (0, hdr))
            dr = ImageDraw.Draw(canvas)
            title = (f"{NAME[slug]} — islands needing identification "
                     f"({gi} of {len(split(need_list, MAX_PER_PLATE))})")
            dr.text((12, 8), title, font=f_tt, fill=INK)
            near = sheet.get("mainland_px", 0)
            dr.text((12, 42),
                    f"{len(group)} islands to identify (red) · {ctx} already "
                    f"named in frame (grey, for extending a known group) · "
                    f"native crop {cw}×{ch} px at ×{sc:.2f}{far_txt}",
                    font=f_hd, fill=(60, 66, 74))
            dr.text((12, 66),
                    "FILL IN per red ID: chain/group · name · geology "
                    "(volcanic? hotspot? arc? continental fragment?). "
                    "IDs match AUTHOR_ISLAND_GAZETTEER_v2.csv and the "
                    "table appended to AUTHOR_GAZETTEER_TABLES.md.",
                    font=f_hd, fill=(60, 66, 74))
            dr.text((12, 92),
                    "Grey = already authored in round 1 (R41) — shown only as "
                    "context; nothing grey needs an answer.",
                    font=f_hd, fill=(110, 116, 124))
            dr.rectangle([12, 114, 26, 126], outline=NEED, width=3)
            dr.text((32, 110), "needs identification", font=f_sm, fill=NEED)
            dr.rectangle([190, 114, 204, 126], outline=KNOWN, width=2)
            dr.text((210, 110), "already named", font=f_sm, fill=KNOWN)

            fn = f"islands_id_{slug}_{gi:02d}_v2.png"
            canvas.save(OUTD / fn)
            (PUB / fn).write_bytes((OUTD / fn).read_bytes())
            n_plates += 1
            manifest["plates"].append(
                {"file": fn, "sheet": slug, "n_need": len(group),
                 "n_context": ctx, "ids": [m["id"] for m in group]})
            print(f"  {fn}: {len(group)} to identify, {ctx} context",
                  flush=True)

            table_lines += [
                "", f"#### {NAME[slug]} — plate `{fn}`", "",
                "| ID | area (sq mi) | group so far | chain/group | name | "
                "geology |", "|---|---:|---|---|---|---|"]
            for m in sorted(group, key=lambda m: -float(
                    m["_row"].get("rough_sqmi") or 0)):
                r = m["_row"]
                a = (f"{float(r['rough_sqmi']):,.0f}"
                     if r.get("rough_sqmi") else "—")
                g = r.get("group") if not unnamed(r.get("group")) else "—"
                table_lines.append(
                    f"| {m['id']} | {a} | {g} |  |  |  |")

    (OUTD / "report.json").write_text(
        json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")

    hdr = ["", "## Island identification round 2 — plates + fill-in "
           f"({date.today()})", "",
           f"**{n_plates} zoom plates** in `Review/overlays and ai output/"
           "islands_id_{sheet}_{n}.png` (also in "
           "`rf1/island_idplates_20260921_v1/`). Red boxes need an answer; "
           "grey boxes are round-1 names shown so a known group can be "
           "extended. Every plate is a native-resolution crop grown to reach "
           "the mainland coast where one is near.", "",
           "Fill in **chain/group**, **name** and **geology** per ID. "
           "Blank rows are fine — later rounds append, exactly as round 1 "
           "did (R41).", ""]
    with open(GAZ_TABLE, "a", encoding="utf-8") as f:
        f.write("\n".join(hdr + table_lines) + "\n")

    print(f"\npublished {n_plates} plates; fill-in tables appended to "
          f"{GAZ_TABLE.name}")


if __name__ == "__main__":
    main()
