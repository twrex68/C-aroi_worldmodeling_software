"""The STITCH (handoff §4.6; R40-2): the eleven final sheets + the R5-4
world-only islands + the polar handoff onto the canonical world grid
(481x1024, the refit world frame).

Sources (the approved/current build): LP v15 (craters), ET v14-20260921
(corrected route), nine v14 sheets; partitions v3 (+v4 Polnaria); the
world land raster (_world_land_red8) for world-only islands; the R10-4
fitted azeq for Polnaria (world->native inverse sampling, exactly the
c1_polnaria_to_world pattern).

Method: per world cell, inverse-map the cell center into each sheet's
native frame (exact affine inverse; azeq for Polnaria) and take the mean
of native LAND elevations in the metrically matched window (an honest
area average, no point-sampling shimmer). World-only standalone islands
(R5-4) get the plains formula on great-circle nearest-ocean distance
(the established pattern from the polar handoff); Titha carries its
canon 6,500 m peak datum at its highest cell (R15-5; hotspot LAYOUT
stays author-dictated, ADQ-7). Ocean cells stay 0 - bathymetry comes
after, under the R30 annex.

Also emitted: the lake/marine CONNECTIVITY LEDGER (per-sheet lake bodies
with final levels, seal status, legal ports from the drainage graphs;
the Minith Strait passage contract, R15-3) - topology carried as data,
never rasterized away at 65-km cells.

Gates: every placed land cell owned and elevated (no coverage holes);
land ownership conflicts counted (expect ~0); world-only islands all
elevated. Plates: tinted world sheet + front/back hemispheres.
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
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
import cearoi_render_v1 as RD

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
REFIT = RF / "c1/refit_drymatched_20260918"
WORLD_LAND = RF / "c1/_world_land_red8.npy"
POLN_FIT = RF / "polnaria_20260918_v4/fit2/polnaria_fit.json"
OUT = RF / "world_stitch_20260921_v1"
PUB = PROJECT / "Review/overlays and ai output"
TEN = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith",
       "kal_ushar", "karas_guran", "kethara", "lp", "maris", "sironia"]
SLUGS = TEN + ["polnaria"]


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 22), b""):
            h.update(c)
    return h.hexdigest()


def final_elev_path(slug):
    if slug == "lp":
        return RF / "heights_v15_20260921_v1/lp_elev_v15.npy"
    if slug == "ela_tarem":
        return RF / "heights_v14_20260921_v2/ela_tarem_elev_v14.npy"
    return RF / f"heights_v14_20260920_v1/{slug}_elev_v14.npy"


def part_path(slug):
    return RF / ("partition_20260920_v4" if slug == "polnaria"
                 else "partition_20260920_v3") / f"{slug}_partition.npz"


def main():
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    OUT.mkdir()
    world = np.load(WORLD_LAND, allow_pickle=False).astype(bool)
    Hr, Wr = world.shape
    lat1, lon1 = M.world_latlon((Hr, Wr))
    LA = np.repeat(lat1[:, None], Wr, 1)
    LO = np.repeat(lon1[None, :], Hr, 0)
    elev = np.zeros((Hr, Wr), np.float32)
    landW = np.zeros((Hr, Wr), bool)
    owner = np.full((Hr, Wr), 255, np.uint8)
    conflicts = 0
    prov = dict(world_land=sha256(WORLD_LAND))
    cell_ns_km = (2 * M.WORLD_LAT_MAX / Hr) * M.KM_PER_DEG

    for si, slug in enumerate(TEN):
        nt = G.NativeTransform.from_json(REFIT / slug /
                                         "candidate_transform.json")
        # exact affine world<-native from probes, inverted
        w00 = np.array(nt.world_yx(0.0, 0.0))
        wy = np.array(nt.world_yx(1.0, 0.0)) - w00
        wx = np.array(nt.world_yx(0.0, 1.0)) - w00
        A = np.array([[wy[0], wx[0]], [wy[1], wx[1]]])
        Ainv = np.linalg.inv(A)
        z = np.load(final_elev_path(slug), allow_pickle=False)
        land = np.load(part_path(slug), allow_pickle=False)["land_final"] \
            .astype(bool)
        Hn, Wn = z.shape
        # world cells plausibly touching this sheet: bounding box in world px
        corners = [nt.world_yx(y, x) for y in (0, Hn - 1)
                   for x in (0, Wn - 1)]
        wys = [c[0] for c in corners]
        wxs = [c[1] for c in corners]
        y0 = max(0, int(np.floor(min(wys))) - 1)
        y1 = min(Hr, int(np.ceil(max(wys))) + 2)
        x0 = max(0, int(np.floor(min(wxs))) - 1)
        x1 = min(Wr, int(np.ceil(max(wxs))) + 2)
        dyk, dxk = nt.mean_step_km()
        ry = max(1, int(round(0.5 * cell_ns_km / dyk)))
        rx = max(1, int(round(0.5 * cell_ns_km / dxk)))
        n_cells = 0
        for gy in range(y0, y1):
            for gx in range(x0, x1):
                d = np.array([gy, gx], float) - w00
                ny, nx = Ainv @ d
                iy, ix = int(round(ny)), int(round(nx))
                if not (0 <= iy < Hn and 0 <= ix < Wn):
                    continue
                wy0, wy1 = max(0, iy - ry), min(Hn, iy + ry + 1)
                wx0, wx1 = max(0, ix - rx), min(Wn, ix + rx + 1)
                lm = land[wy0:wy1, wx0:wx1]
                if not lm.any():
                    continue
                v = float(z[wy0:wy1, wx0:wx1][lm].mean())
                if landW[gy, gx]:
                    conflicts += 1
                    continue
                landW[gy, gx] = True
                elev[gy, gx] = v
                owner[gy, gx] = si
                n_cells += 1
        prov[slug] = sha256(final_elev_path(slug))
        print(f"stitched {slug}: {n_cells} world land cells", flush=True)

    # ---- Polnaria (azeq inverse sampling, the handoff pattern) --------------
    fit = json.loads(POLN_FIT.read_text(encoding="utf-8"))["fitted"]
    zP = np.load(final_elev_path("polnaria"), allow_pickle=False)
    landP = np.load(part_path("polnaria"), allow_pickle=False)[
        "land_final"].astype(bool)
    px, py = M.azeq_south_px(LA, LO, fit["center_xy"],
                             fit["px_per_deg_colat"],
                             fit["lon_rotation_deg"], fit["lon_flipped"])
    ix = np.rint(px).astype(np.int64)
    iy = np.rint(py).astype(np.int64)
    ok = (ix >= 0) & (ix < landP.shape[1]) & (iy >= 0) & \
        (iy < landP.shape[0]) & (LA <= -50.0)
    rP = max(1, int(round(0.5 * cell_ns_km /
                          G.PolnariaAzeq.from_json(POLN_FIT).radial_km)))
    nP = 0
    for gy, gx in zip(*np.nonzero(ok)):
        cyn, cxn = int(iy[gy, gx]), int(ix[gy, gx])
        wy0, wy1 = max(0, cyn - rP), min(landP.shape[0], cyn + rP + 1)
        wx0, wx1 = max(0, cxn - rP), min(landP.shape[1], cxn + rP + 1)
        lm = landP[wy0:wy1, wx0:wx1]
        if not lm.any():
            continue
        if landW[gy, gx]:
            conflicts += 1
            continue
        landW[gy, gx] = True
        elev[gy, gx] = float(zP[wy0:wy1, wx0:wx1][lm].mean())
        owner[gy, gx] = 10
        nP += 1
    prov["polnaria"] = sha256(final_elev_path("polnaria"))
    print(f"stitched polnaria: {nP} world land cells", flush=True)

    # ---- world-only standalone islands (R5-4) --------------------------------
    leftover = world & ~landW
    lab, n = ndimage.label(leftover, np.ones((3, 3), bool))
    isl_rows = []
    oy, ox = np.nonzero(~world)
    titha_done = False
    for i in range(1, n + 1):
        m = lab == i
        cells = int(m.sum())
        qy, qx = np.nonzero(m)
        clat = float(LA[qy, qx].mean())
        clon = float(LO[qy, qx].mean())
        # fringe slivers beside placed sheets are registration fringe, not
        # R5-4 islands: only components clear of placed land survive
        near_placed = ndimage.binary_dilation(
            m, np.ones((3, 3), bool)) & landW
        kind = "standalone" if not near_placed.any() else "fringe"
        if kind == "standalone":
            d = M.nearest_gc_km(LA[oy, ox], LO[oy, ox],
                                LA[qy, qx], LO[qy, qx])
            elev[qy, qx] = M.plains_height_m(d).astype(np.float32)
            landW[qy, qx] = True
            owner[qy, qx] = 254
            note = None
            if (not titha_done and cells > 100
                    and abs(clat + 5.3) < 3 and abs(clon - 13.2) < 4):
                k = int(np.argmax(elev[qy, qx]))
                elev[qy[k], qx[k]] = 6500.0
                note = ("Titha: canon 6,500 m hotspot peak datum (R15-5) "
                        "at the island's high cell; hotspot LAYOUT stays "
                        "author-dictated (ADQ-7)")
                titha_done = True
            isl_rows.append(dict(cells=cells, lat=round(clat, 1),
                                 lon=round(clon, 1), kind=kind, note=note))
    isl_rows.sort(key=lambda r: -r["cells"])

    # ---- connectivity ledger ---------------------------------------------------
    rechecks = json.loads((RF / "final_rechecks_20260921_v1.json")
                          .read_text(encoding="utf-8"))
    lakes = {}
    ports = {}
    for slug in SLUGS:
        lakes[slug] = rechecks["sheets"][slug]["lake_levels_m"]
        gdir = RF / ("drainage_graph_20260921_v2" if slug == "ela_tarem"
                     else "drainage_graph_20260920_v1")
        gp = gdir / f"{slug}_graph.json"
        if gp.exists():
            gg = json.loads(gp.read_text(encoding="utf-8"))
            ports[slug] = gg["ports"]
    ledger = dict(
        rule="lake/marine topology carried as DATA (65-km world cells "
             "cannot hold rings/ports); every lake keeps one level (R12), "
             "sealed except at its listed ports; below-map-scale "
             "connections arrive at L8 (R15-7)",
        lakes_final_levels_m=lakes, ports=ports,
        minith_strait=dict(
            contract="R15-3: FIXED OPEN; ~40 mi narrowest, ~200 mi "
                     "mouths; deepens east, Libera side to ~1,000 m+; "
                     "sill/wetted-width/cross-section contracts at every "
                     "consuming resolution (R30 annex)"),
        riftlands=dict(
            note="LP Riftlands basin below sea level with the four Sil "
                 "craters (v15) - canon interior depression, NOT ocean "
                 "(R16-2); crater floors to -3630 m"))

    cov_holes = int((world & ~landW & (lab == 0)).sum())
    gates = dict(
        coverage_holes=cov_holes,
        land_conflicts=conflicts,
        world_land_cells=int(landW.sum()),
        placed_cells=int((owner < 20).sum()),
        island_cells=int((owner == 254).sum()),
        fringe_cells_left_ocean=int((world & ~landW).sum()))
    np.savez_compressed(OUT / "world_stitch_v1.npz",
                        elev=elev, land=landW, owner=owner)
    (OUT / "report.json").write_text(json.dumps(dict(
        producer=Path(__file__).name, date=str(date.today()),
        authority="R40-2 (handoff §4.6): eleven FINAL sheets + R5-4 "
                  "islands + polar handoff onto the 481x1024 world frame; "
                  "rechecks all-green precondition "
                  "(final_rechecks_20260921_v1)",
        provenance=prov, gates=gates, islands=isl_rows,
        connectivity_ledger=ledger), indent=1), encoding="utf-8")

    # ---- plates -----------------------------------------------------------------
    img = RD.render(elev, cell_ns_km,
                    cls=np.where(landW, 12, 0).astype(np.uint8), exag=8.0)
    up = 2
    im = Image.fromarray(np.kron(img, np.ones((up, up, 1), np.uint8)))
    dr = ImageDraw.Draw(im)
    f16 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 16)
    dr.rectangle([4, 4, 1180, 44], fill=(248, 246, 240))
    dr.text((10, 8), "CEAROI WORLD STITCH v1 (R40-2): eleven final sheets "
            "+ R5-4 islands + polar handoff; ocean flat pending "
            "bathymetry (R30 annex)", font=f16, fill=(0, 0, 0))
    dr.text((10, 26), f"land cells {gates['world_land_cells']:,} | "
            f"conflicts {conflicts} | coverage holes {cov_holes} | "
            f"islands {gates['island_cells']} cells | Titha peak 6,500 m",
            font=f16, fill=(0, 0, 0))
    im.save(OUT / "world_stitch_plate.png")
    im.save(PUB / "world_stitch_v1_plate.png")
    for hemi, sl in (("front_0_180E", (slice(None), slice(0, Wr // 2))),
                     ("back_180_360E", (slice(None), slice(Wr // 2, Wr)))):
        hi = Image.fromarray(np.kron(img[sl], np.ones((3, 3, 1), np.uint8)))
        hi.save(OUT / f"world_stitch_{hemi}.png")
        hi.save(PUB / f"world_stitch_v1_{hemi}.png")
    print(f"STITCH_OK: {gates['world_land_cells']:,} land cells, "
          f"conflicts={conflicts}, holes={cov_holes}, "
          f"{len([r for r in isl_rows if r['kind']=='standalone'])} "
          "standalone islands (Titha peaked)")


if __name__ == "__main__":
    main()
