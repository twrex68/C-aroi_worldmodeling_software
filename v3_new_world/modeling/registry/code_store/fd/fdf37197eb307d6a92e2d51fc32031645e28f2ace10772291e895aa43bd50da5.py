"""Glacial overlay v1 — the consumer-facing glacial product (R33-1 / ADQ-17c).

The DT audit's DT-07 architecture: glaciation is an OVERLAY, not a district
attribute. This generation supersedes the v7-embedded `glacial` field as the
thing consumers read (the v7 field remains as that generation's record).

Per sheet: the overlay carries v7's corrected record-level selection
unchanged (area-weighted, author designations first, closest-feasible share —
Kethara 50.7%; KG-E031's erroneous 43°S default stays dropped). On LP, where
one district (LP-E037, v6 LP-E036) holds 93% of the cold lake-district area
and record granularity can only realize 7.3% or 100%, the author accepted
option (c): SEEDED CONNECTED CHUNKS of that record's cold-latitude blocks
are added, in stable-seeded order, while they bring the share closer to 50%.
The chunk boundary is latitude + seed — deterministic, area-weighted, not
invented geography. Chunks are ~8-block connected pieces (seeded k-means on
block coordinates, then connected-component relabel), so the realized share
can approach 0.5 finely without block-level speckle.

Outputs (`rf1/glacial_overlay_20260920_v1/`): per-sheet `{slug}_glacial.npz`
(block-grid bool `glacial`, plus `chunk_id` int16 on LP), one
`glacial_overlay_v1.json` (per-record status, LP chunk table, shares,
provenance hashes), and the LP selection plate published for the author.
"""
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_seeds_v1 as SS

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
V7 = RF / "districts_20260920_v7"
OUT = RF / "glacial_overlay_20260920_v1"
PUB = PROJECT / "Review/overlays and ai output"
SLUGS = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith",
         "kal_ushar", "karas_guran", "kethara", "lp", "maris", "polnaria",
         "sironia"]
PROJECT_SEED = 20260918
S8 = np.ones((3, 3), bool)
CHUNK_BLOCKS = 8
SHARE_TOL = 0.02


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def kmeans(ys, xs, k, seed):
    pts = np.stack([ys, xs], 1).astype(np.float64)
    rng = np.random.default_rng(seed)
    ctr = pts[rng.choice(len(pts), k, replace=False)]
    for _ in range(15):
        d2 = ((pts[:, None, :] - ctr[None]) ** 2).sum(-1)
        lab = d2.argmin(1)
        for j in range(k):
            m = lab == j
            if m.any():
                ctr[j] = pts[m].mean(0)
    return lab


def lp_chunk_selection(rep, z, sheet_doc):
    """R33-1: chunk LP-E037's cold blocks; greedy seeded add toward 0.5."""
    inst, lat, area = z["instance"], z["lat_blk"], z["area_blk_km2"]
    cold = np.abs(lat) > 55.0
    recs = {r["district_instance_id"]: r for r in rep["instances"]}
    d13 = [r for r in rep["instances"] if r["class_id"] == "D13"]
    total_cold = sum(r["geometry"]["cold_area_km2"] for r in d13)
    authored = [r for r in d13 if r["glacial"]]          # v7: authored only
    glacial = np.zeros(inst.shape, bool)
    for r in authored:
        nid = int(r["district_instance_id"].split("E")[-1])
        glacial |= (inst == nid) & cold
    got = float(area[glacial].sum())

    # the giant: largest unselected cold record (LP-E037 by construction)
    giant = max((r for r in d13 if not r["glacial"]),
                key=lambda r: r["geometry"]["cold_area_km2"])
    gnid = int(giant["district_instance_id"].split("E")[-1])
    gmask = (inst == gnid) & cold
    ys, xs = np.nonzero(gmask)
    k = max(2, int(round(len(ys) / CHUNK_BLOCKS)))
    lab = kmeans(ys, xs, k, SS.feature_seed(
        PROJECT_SEED, "lp", "glacial-chunks", giant["stable_feature_id"]))
    # connected relabel: every chunk is 8-connected
    chunk_grid = np.zeros(inst.shape, np.int16)
    cid = 0
    chunks = []
    for j in range(k):
        m = np.zeros(inst.shape, bool)
        m[ys[lab == j], xs[lab == j]] = True
        cl, cn = ndimage.label(m, S8)
        for i in range(1, cn + 1):
            cid += 1
            cm = cl == i
            chunk_grid[cm] = cid
            chunks.append(dict(chunk=cid, n_blocks=int(cm.sum()),
                               area_km2=float(area[cm].sum()),
                               seed=SS.feature_seed(
                                   PROJECT_SEED, "lp", "glacial-chunk-order",
                                   giant["stable_feature_id"], cid)))
    chunks.sort(key=lambda c: c["seed"])
    selected = []
    for c in chunks:
        w = c["area_km2"]
        if abs((got + w) / total_cold - 0.5) <= abs(got / total_cold - 0.5):
            got += w
            c["selected"] = True
            selected.append(c["chunk"])
            glacial |= chunk_grid == c["chunk"]
        else:
            c["selected"] = False
    share = got / total_cold
    assert abs(share - 0.5) <= SHARE_TOL, f"share {share} misses tolerance"
    giant_part = ("partial glacial overlay: R33-1 chunks "
                  f"{len(selected)}/{len(chunks)} of its cold-latitude blocks")
    sheet_doc.update(
        mode="R33-1 option (c): sub-district chunks on " +
             giant["district_instance_id"],
        total_cold_km2=round(total_cold, 1),
        glacial_km2=round(got, 1), share=round(share, 4),
        authored=[r["district_instance_id"] for r in authored],
        chunked_record=dict(id=giant["district_instance_id"],
                            v6=giant["v6_display_id"],
                            stable=giant["stable_feature_id"],
                            n_chunks=len(chunks), n_selected=len(selected),
                            status=giant_part),
        chunks=chunks)
    per_record = []
    for r in d13:
        if r["glacial"]:
            st = "glacial (author designation)"
        elif r["district_instance_id"] == giant["district_instance_id"]:
            st = giant_part
        else:
            st = "not glacial"
        per_record.append(dict(id=r["district_instance_id"], status=st))
    sheet_doc["records"] = per_record
    return glacial, chunk_grid


def main():
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    OUT.mkdir(parents=True)
    doc = dict(producer=Path(__file__).name, date=str(date.today()),
               authority=("R33-1 (ADQ-17 option c accepted); v7 corrected "
                          "record-level selection carried on all other "
                          "sheets; supersedes the v7-embedded glacial field "
                          "as the consumer-facing overlay"),
               provenance={}, sheets={})
    for slug in SLUGS:
        z = np.load(V7 / f"{slug}_districts.npz", allow_pickle=False)
        rep = json.loads((V7 / f"{slug}_districts.json").read_text(
            encoding="utf-8"))
        doc["provenance"][slug] = dict(
            npz=sha256_file(V7 / f"{slug}_districts.npz"),
            json=sha256_file(V7 / f"{slug}_districts.json"))
        sheet_doc = {}
        if slug == "lp":
            glacial, chunk_grid = lp_chunk_selection(rep, z, sheet_doc)
            np.savez_compressed(OUT / f"{slug}_glacial.npz", glacial=glacial,
                                chunk_id=chunk_grid)
        else:
            glacial = z["glacial"].astype(bool)
            g = rep.get("glacial", {})
            sheet_doc = dict(mode="v7 record-level (carried)",
                             share=g.get("share"),
                             authored=g.get("authored", []),
                             selected=g.get("selected", []))
            np.savez_compressed(OUT / f"{slug}_glacial.npz", glacial=glacial)
        sheet_doc["glacial_blocks"] = int(glacial.sum())
        doc["sheets"][slug] = sheet_doc
    (OUT / "glacial_overlay_v1.json").write_text(json.dumps(doc, indent=1),
                                                 encoding="utf-8")

    # ---- LP plate ------------------------------------------------------------
    z = np.load(V7 / "lp_districts.npz", allow_pickle=False)
    gz = np.load(OUT / "lp_glacial.npz", allow_pickle=False)
    d, inst, lat = z["district"], z["instance"], z["lat_blk"]
    glacial, chunk_grid = gz["glacial"].astype(bool), gz["chunk_id"]
    Hb, Wb = d.shape
    up = 12
    img = np.full((Hb * up, Wb * up, 3), (205, 218, 228), np.uint8)
    img[np.kron(d > 0, np.ones((up, up), bool))] = (225, 220, 205)
    img[np.kron(d == 7, np.ones((up, up), bool))] = (110, 170, 200)
    cold_edge = (np.abs(lat) > 55.0)
    ce = np.kron(cold_edge, np.ones((up, up), bool))
    img[ce & ~ndimage.binary_erosion(ce)] = (120, 60, 160)
    gu = np.kron(glacial, np.ones((up, up), bool))
    hatch = (np.add.outer(np.arange(Hb * up), np.arange(Wb * up)) % 6) < 2
    img[gu & hatch] = (240, 250, 255)
    cu = np.kron(chunk_grid.astype(np.int32), np.ones((up, up), np.int32))
    eu = np.zeros(cu.shape, bool)
    eu[:-1] |= cu[:-1] != cu[1:]
    eu[:, :-1] |= cu[:, :-1] != cu[:, 1:]
    img[eu & (cu > 0)] = (30, 60, 90)
    canvas = Image.new("RGB", (Wb * up + 470, max(Hb * up, 420)),
                       (248, 246, 240))
    canvas.paste(Image.fromarray(img), (0, 0))
    dr = ImageDraw.Draw(canvas)
    f18 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
    f14 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)
    lx = Wb * up + 14
    sd = doc["sheets"]["lp"]
    dr.text((lx, 8), "LP glacial overlay (R33-1, ADQ-17c)", font=f18,
            fill=(0, 0, 0))
    for i, t in enumerate([
            "Blue = D13 lake districts; purple line = |lat|=55.",
            "White hatch = GLACIAL overlay; dark edges = the",
            f"seeded connected chunks of {sd['chunked_record']['id']}",
            f"({sd['chunked_record']['v6']} in the v6 plates).",
            f"Chunks selected: {sd['chunked_record']['n_selected']}"
            f"/{sd['chunked_record']['n_chunks']};"
            f" share {sd['share']:.3f} of cold lake-district area",
            f"(target ~0.5; authored {', '.join(sd['authored'])} first).",
            "Boundary = latitude + seed, deterministic;",
            "no district class changed."]):
        dr.text((lx, 40 + 19 * i), t, font=f14, fill=(20, 20, 20))
    canvas.save(OUT / "lp_glacial_overlay_plate.png")
    canvas.save(PUB / "lp_glacial_overlay_plate.png")
    print(f"GLACIAL_OVERLAY_OK: LP share {sd['share']:.4f} "
          f"({sd['chunked_record']['n_selected']}/"
          f"{sd['chunked_record']['n_chunks']} chunks); "
          f"sheets: { {s: v['glacial_blocks'] for s, v in doc['sheets'].items()} }")


if __name__ == "__main__":
    main()
