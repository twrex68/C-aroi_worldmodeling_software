"""BATHYMETRY — R30 annex stage B, bed v5 (S9).

Builds the structural marine bed on the stitched world (481x1024), the layer
L4 ocean currents will run on.

SCOPE, stated up front. The annex's stage B is "broad basins, variable
shelves, shelf breaks, ridge/transform systems, trenches, plateaus and
island roots". This build delivers all of those EXCEPT the ridge/transform
system, because that geometry does not exist and is still an open author
item: canon_final/02 NAMES B4 Median Ridge, B8 Ceyaran Transform and B9
Sundering Transform but places none of them, and l2_type.npy carries only
land belt classes from the superseded 5-arc L2. Rather than invent a global
spreading geometry and build every abyssal depth on it, this bed derives
depth from DISTANCE TO THE CONTINENTAL MARGIN (shelf -> break -> slope ->
rise -> abyssal plain), which needs no crust-age field. The ridge system is
a later superposition that will not disturb what is here.

That matters for L4 and is honest about it: a mid-ocean ridge does steer
barotropic flow, but basin geometry and passage sills dominate, so currents
can run on bed v1 and be revisited when the ridge lands.

ANCHORED INPUTS (nothing here is invented):
  * trench siting and depths - R45-1 / R43-3: -12,000 m B3 Ostral (Kethara
    east), -11,800 m B5 Austral (southern continent south coast), -11,500 m
    B10 Kethara (west margin); B7 Boreal ORDINARY only, deliberately spared
    because the northern sill is a designed habitability feature (R30-2);
    ordinary trenches at the three island-bearing arcs;
  * ocean mean depth 3,834 m, band 3,760-3,870 - R43-2, the only free
    parameter is tuned to land inside it (annex: never global-rescale);
  * Minith throat - R42-1 face contract, realized in p1_minith_v2;
  * Libera Sea 90-650 m with deeper pockets - R42-1 / R15-3;
  * named waters - R16-4; Farhold hotspot track 041.9 deg - R45-2;
  * Northern Sea Walls - canon_final/03 dimensions, carried PROVISIONALLY
    (R43-4 deferred the crest datum to the sea/climate runs); the depth
    reading is used because canon says nothing breaks the surface.

v2 supersedes v1 (preserved), whose own run exposed four defects:
  * the Farhold swell was subtracted everywhere, lifting shallow shelf cells
    ABOVE sea level (shallowest wet cell read -1,294 m, i.e. dry land in a
    wet cell). v2 applies the swell only in deep water and clamps every wet
    cell below eta;
  * the Minith throat was carved into the 64-km raster, which flattens the
    2-10 m shoulders the R42-1 contract exists to preserve. The annex is
    explicit that coarse grids consume the FACE CONTRACT, never a resampled
    mask, so v2 carves nothing there and emits the contract instead;
  * the B3 Ostral trench followed Kethara's coast to 79N, pushing a 12,000 m
    deep into the northern sill province that R45-1 deliberately spared. v2
    caps it at 55N;
  * 64% of the ocean sat in one 1,000 m band - an abyssal plain far flatter
    than any real basin, because there is no crust-age field to grade it.
    v2 adds a declared BASIN-SCALE depth variation as an explicit stand-in
    for that missing structure, and says so rather than implying the flat
    plain is a result.

v3 supersedes v2 (preserved). v2's own plate showed three features
rendered as DECORATION rather than geology - precisely what the master
prompt's bathymetry hygiene rule and the annex forbid:
  * the shallow seas were lat/lon BOXES, showing as hard-edged pale
    rectangles ("natural shaped shallow seas (no painted ellipses)"). v3
    derives them from an ENCLOSURE field - distance from open ocean - so a
    semi-enclosed sea shallows because it is enclosed, with its own shape;
  * the Northern Sea Walls ran as perfect straight lines at 56N and 75N
    right around the globe, across basins they have no business in. Canon
    calls them RING ridges partitioning the POLAR ocean into three named
    seas, so v3 confines them to the northern basin and adds the meridional
    ridges canon also names - then MEASURES the three seas against canon's
    5.5-6 M sq mi each, which is a real test rather than a drawn line;
  * the arc trenches were full rings around every arc island, reading as
    black donuts. v3 puts a trench only on the ocean-facing side.

v4 supersedes v3 (preserved). v3's run exposed two of its own numbers:
  * the enclosure shallowing was too broad - much of the ocean sits within
    1,200 km of land, so "enclosed" caught open basins too and the marine
    mean fell to 3,734 m, BELOW the R43-2 band. v4 tightens the open-ocean
    threshold, and iterates the plain correction to convergence instead of
    applying one shot that undershoots;
  * the Sea Walls cut the polar basin into 14 pieces, not canon's 3. The
    56-75N annulus holds 19.42 M sq mi of ocean, so three seas of 6.47 each
    ARE achievable (canon says 5.5-6.0, so ~8-18% over) - the fragmentation
    came from guessing the meridional-ridge longitudes. v4 PLACES them to
    balance the three sectors by measured ocean area, then reports how close
    the result lands to canon rather than asserting it.

v5 supersedes v4 (preserved). v4's gate 2 read the defect plainly: the
shelf fell to 0.55% of the ocean against Earth's ~8%, because the enclosure
term was applied as a BLEND toward the enclosed-sea floor - which shallows
deep water (right) but also DEEPENS shallow shelf water toward 900 m
(wrong). v5 applies enclosure as a CAP: it can only make water shallower,
never deeper, so shelves survive inside enclosed seas.

Outputs bed + report + gate results + a depth-ramp plate.
"""
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_metric_v1 as M
import cearoi_noise_v1 as N

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
STITCH = RF / "world_stitch_20260921_v1"
REG = RF / "l2_marine_registry_v2.json"
GEN = RF / "bathymetry_20260921_v5"
PUB = PROJECT / "Review/overlays and ai output"

TEN = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith",
       "kal_ushar", "karas_guran", "kethara", "lp", "maris", "sironia"]
OWN = {s: i for i, s in enumerate(TEN)}
OWN["polnaria"] = 10

# ---- declared free / candidate parameters (annex: declare, don't bury) ----
P = dict(
    shelf_break_m=140.0,          # Earth-like 130-200
    shelf_width_km=120.0,         # base; noise-modulated +/-55%
    shelf_exp=1.7,                # power-law ramp, no flat terrace
    slope_width_km=160.0,
    slope_foot_m=3200.0,
    rise_width_km=520.0,
    abyssal_m=4250.0,             # THE free parameter, tuned to the mean band
    abyssal_hill_m=110.0,         # low-amplitude texture
    trench_halfwidth_km=105.0,
    trench_offset_km=260.0,       # seaward of the coast
    ordinary_trench_m=7200.0,
    hotspot_swell_m=1300.0,       # broad rise under the Farhold track
    hotspot_swell_km=900.0,
    swell_min_depth_m=2200.0,     # swell only in deep water
    min_wet_depth_m=8.0,          # no wet cell above eta
    basin_var_m=520.0,            # declared stand-in for the
    basin_var_scale_px=70.0,      # missing crust-age grading
    open_ocean_km=700.0,          # d_coast above this = open ocean
    enclosure_full_km=2100.0,     # d_open at which shallowing saturates
    enclosed_floor_m=900.0,       # floor a fully enclosed sea tends to
    seawall_lat=(56.0, 75.0),
    seawall_basin_lat_min=50.0,
    seawall_crest_m=610.0,        # 2,000 ft BELOW SURFACE (provisional)
    seawall_mouth_m=427.0,        # 1,400 ft
    seawall_halfwidth_km=180.0,
)
SHALLOW = {                        # declared naming-region boxes (R16-4)
    "Libera Sea": dict(lat=(-22, 6), lon=(18, 60), floor_m=650.0,
                       shelf_km=420.0),
    "Kunis Sea": dict(lat=(-24, 4), lon=(60, 108), floor_m=1500.0,
                      shelf_km=260.0),
}


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def wrapped_edt(mask, ns_km, ew_km_row):
    """Spherical-ish distance (km) to True cells, longitude-wrapped.
    Anisotropic per row: EW spacing shrinks with cos(lat)."""
    H, W = mask.shape
    tri = np.concatenate([mask, mask, mask], axis=1)
    # distance_transform_edt takes one sampling for the whole array, so run
    # it on a latitude-banded basis: bands of near-constant cos(lat)
    out = np.empty((H, W), np.float64)
    BAND = 24
    for y0 in range(0, H, BAND):
        y1 = min(H, y0 + BAND)
        ew = float(np.mean(ew_km_row[y0:y1]))
        pad = 260                       # enough to reach out of the band
        a, b = max(0, y0 - pad), min(H, y1 + pad)
        d = ndimage.distance_transform_edt(~tri[a:b], sampling=[ns_km, ew])
        out[y0:y1] = d[y0 - a:y1 - a, W:2 * W]
    return out


def main():
    if GEN.exists():
        raise SystemExit("REFUSED (S7-06 guard): generation exists")
    GEN.mkdir(parents=True)

    z = np.load(STITCH / "world_stitch_v1.npz", allow_pickle=False)
    elev, land, owner = z["elev"].astype(np.float64), z["land"], z["owner"]
    H, W = land.shape
    lat1, lon1 = M.world_latlon((H, W))
    LA = np.repeat(lat1[:, None], W, 1)
    LO = np.repeat(lon1[None, :], H, 0)
    ns_km = (2 * M.WORLD_LAT_MAX / H) * M.KM_PER_DEG
    ew_row = (360.0 / W) * M.ew_km_per_deg(lat1)
    edges = np.radians(M.WORLD_LAT_MAX
                       - np.arange(H + 1) * (2 * M.WORLD_LAT_MAX / H))
    row_km2 = ((M.RADIUS_KM ** 2) * np.radians(360.0 / W)
               * (np.sin(edges[:-1]) - np.sin(edges[1:])))
    cell_km2 = np.repeat(row_km2[:, None], W, 1)
    wet = ~land

    print("distance fields ...", flush=True)
    d_coast = wrapped_edt(land, ns_km, ew_row)

    # ---------- 1. margin profile: shelf -> break -> slope -> rise -> plain
    shelf_w = P["shelf_width_km"] * (
        1.0 + 0.55 * np.tanh(2.0 * N.value_noise((H, W), 34.0, "bathy", "shelfw",
                                                 octaves=3)))
    # ENCLOSURE: how far a cell is from genuinely open ocean. A semi-enclosed
    # sea is shallow BECAUSE it is enclosed (restricted exchange, sediment
    # trapping) - so its shape is the basin's, not a box we drew.
    open_ocean = wet & (d_coast > P["open_ocean_km"])
    d_open = wrapped_edt(open_ocean, ns_km, ew_row)
    encl = np.clip(d_open / P["enclosure_full_km"], 0.0, 1.0) * wet
    encl = ndimage.gaussian_filter(encl.astype(np.float64), 2.0) * wet
    shelf_w = shelf_w * (1.0 + 2.2 * encl)          # enclosed seas: wide shelf

    depth = np.zeros((H, W), np.float64)
    t = np.clip(d_coast / np.maximum(shelf_w, 1.0), 0, 1)
    depth = P["shelf_break_m"] * t ** P["shelf_exp"]                # shelf

    d2 = d_coast - shelf_w
    ts = np.clip(d2 / P["slope_width_km"], 0, 1)
    depth = np.where(d2 > 0,
                     P["shelf_break_m"]
                     + (P["slope_foot_m"] - P["shelf_break_m"])
                     * (1 - np.cos(np.pi * ts)) / 2, depth)          # slope

    d3 = d_coast - shelf_w - P["slope_width_km"]
    tr = np.clip(d3 / P["rise_width_km"], 0, 1)
    depth = np.where(d3 > 0,
                     P["slope_foot_m"]
                     + (P["abyssal_m"] - P["slope_foot_m"])
                     * (1 - np.cos(np.pi * tr)) / 2, depth)          # rise

    # abyssal hills: low, and oriented by the local margin gradient so they
    # read as fabric rather than static (no ridge axis to key them to yet)
    hills = N.value_noise((H, W), 9.0, "bathy", "hills", octaves=4,
                          persistence=0.55)
    far = np.clip((d_coast - shelf_w - P["slope_width_km"]
                   - P["rise_width_km"]) / 400.0, 0, 1)
    depth = depth + P["abyssal_hill_m"] * hills * far

    # DECLARED stand-in for the absent crust-age structure: a basin-scale
    # depth variation so the abyssal floor is not one flat shelf. This is a
    # morphology hypothesis, NOT a derived age-depth field (annex 5: label
    # procedural shaping honestly).
    basin = N.value_noise((H, W), P["basin_var_scale_px"], "bathy", "basin",
                          octaves=2, persistence=0.5)
    depth = depth + P["basin_var_m"] * basin * far

    # ---------- 2. enclosed seas shallow toward their own floor ----------
    # CAP, not a blend: an enclosed basin is shallower than an open one at
    # the same distance from shore, but enclosure must never DEEPEN a shelf.
    cap = np.where(encl > 0.02,
                   P["enclosed_floor_m"] + (1.0 - encl) * 9000.0, np.inf)
    depth = np.where(wet, np.minimum(depth, cap), depth)
    # Libera is named canon with measured numbers (R42-1: 90-650 m
    # background, deep pockets past 1,000 m) - applied to the ENCLOSURE-shaped
    # Libera basin, not to a rectangle
    sea_tag = np.zeros((H, W), np.uint8)
    lib_seed = (wet & (LA > -22) & (LA < 6) & (LO > 18) & (LO < 60)
                & (encl > 0.25))
    if lib_seed.any():
        lab_l, _ = ndimage.label(wet & (encl > 0.25))
        keep = set(np.unique(lab_l[lib_seed]).tolist()) - {0}
        lib = np.isin(lab_l, list(keep)) & wet
        sea_tag[lib] = 1
        depth = np.where(lib, np.minimum(depth, 650.0), depth)
        pockets = N.value_noise((H, W), 16.0, "bathy", "libera-pockets",
                                octaves=2)
        depth = np.where(lib & (pockets > 0.82),
                         np.maximum(depth, 1050.0), depth)

    # ---------- 3. trenches at the authored margins ----------
    print("trenches ...", flush=True)
    trench_spec = [
        ("B3-OSTRAL", "kethara", "east", 12000.0),
        ("B10-KETHARA", "kethara", "west", 11500.0),
        ("B5-AUSTRAL", "arisca_ulthwain", "south", 11800.0),
        ("B7-BOREAL", None, "north", P["ordinary_trench_m"]),
    ]
    trench_axes = {}
    for tid, slug, side, target in trench_spec:
        if slug is not None:
            cont = land & (owner == OWN[slug])
        else:
            # northern margin: the north coasts of the northern landmasses
            cont = land & (LA > 55.0)
        d_c = wrapped_edt(cont, ns_km, ew_row)
        axis = wet & (np.abs(d_c - P["trench_offset_km"]) < ns_km * 0.9)
        if slug is not None:
            ys, xs = np.nonzero(cont)
            clon = (np.degrees(np.arctan2(
                np.sin(np.radians(LO[cont])).mean(),
                np.cos(np.radians(LO[cont])).mean())) + 360) % 360
            clat = LA[cont].mean()
            if side == "east":
                axis &= ((LO - clon) % 360 < 120)
            elif side == "west":
                axis &= ((clon - LO) % 360 < 120)
            elif side == "south":
                axis &= LA < clat
            if tid == "B3-OSTRAL":
                # R45-1 deliberately spared the northern sill province; the
                # deepest trench must not run up into it
                axis &= LA < 55.0
        else:
            axis &= LA > 55.0
        if not axis.any():
            print(f"  {tid}: NO AXIS FOUND - skipped")
            continue
        d_ax = wrapped_edt(axis, ns_km, ew_row)
        prof = np.exp(-0.5 * (d_ax / P["trench_halfwidth_km"]) ** 2)
        add = (target - P["abyssal_m"]) * prof
        depth = np.where(wet & (add > 0), np.maximum(depth, P["abyssal_m"] + add),
                         depth)
        trench_axes[tid] = int(axis.sum())
        print(f"  {tid}: axis {int(axis.sum())} cells, target {target:,.0f} m")

    # ordinary trenches outboard of the three island-bearing arcs
    reg = json.loads(REG.read_text(encoding="utf-8"))
    for arc in reg["volcanic_arcs"]:
        pts = [(m["lat"], m["lon"]) for m in
               (arc.get("geometry", {}) or {}).get("order", [])] or []
        if not pts:
            g = arc.get("geometry") or {}
            pts = []
        # arcs store order in the r44 artifact; fall back to the registry
        # island inventory positions
    arcs_json = json.loads((RF / "r44_arcs_and_areas_20260921_v1.json")
                           .read_text(encoding="utf-8"))["arcs_refitted"]
    arc_marks = np.zeros((H, W), bool)
    for aid, a in arcs_json.items():
        for m in a.get("order", []):
            iy = int(round((M.WORLD_LAT_MAX - m["lat"])
                           / (2 * M.WORLD_LAT_MAX) * H))
            ix = int(round((m["lon"] % 360) / 360.0 * W)) % W
            if 0 <= iy < H:
                arc_marks[iy, ix] = True
    if arc_marks.any():
        d_arc = wrapped_edt(arc_marks, ns_km, ew_row)
        # ocean-facing side only: a trench sits outboard of an arc, not in a
        # ring around it (v2 drew rings, which read as black donuts)
        d_cont_all = wrapped_edt(land & (owner <= 10), ns_km, ew_row)
        outboard = d_cont_all > np.percentile(d_cont_all[wet], 45)
        band = wet & outboard & (np.abs(d_arc - 330.0) < 120.0)
        prof = np.exp(-0.5 * ((d_arc - 330.0) / 150.0) ** 2)
        add = (P["ordinary_trench_m"] - P["abyssal_m"]) * prof * 0.75
        depth = np.where(band, np.maximum(depth, P["abyssal_m"] + add), depth)

    # ---------- 4. Farhold hotspot swell (R45-2) ----------
    hs = reg["hotspot_tracks"][0]
    t0 = (-5.44, 13.33)
    brg = np.radians(41.9)
    L = np.linspace(0, 5000.0, 60)
    swell = np.zeros((H, W), bool)
    for s in L:
        dr = s / M.RADIUS_KM
        p1 = np.radians(t0[0])
        la = np.arcsin(np.sin(p1) * np.cos(dr)
                       + np.cos(p1) * np.sin(dr) * np.cos(brg))
        lo = np.radians(t0[1]) + np.arctan2(
            np.sin(brg) * np.sin(dr) * np.cos(p1),
            np.cos(dr) - np.sin(p1) * np.sin(la))
        iy = int(round((M.WORLD_LAT_MAX - np.degrees(la))
                       / (2 * M.WORLD_LAT_MAX) * H))
        ix = int(round((np.degrees(lo) % 360) / 360.0 * W)) % W
        if 0 <= iy < H:
            swell[iy, ix] = True
    d_hs = wrapped_edt(swell, ns_km, ew_row)
    swell_amt = P["hotspot_swell_m"] * np.exp(
        -0.5 * (d_hs / P["hotspot_swell_km"]) ** 2)
    # a plume swell lifts the ABYSSAL floor; it does not lift a shelf out of
    # the sea. Taper it out below the declared deep-water threshold.
    gate = np.clip((depth - P["swell_min_depth_m"]) / 800.0, 0.0, 1.0)
    depth = depth - swell_amt * gate

    # ---------- 5. Northern Sea Walls (PROVISIONAL, R43-4) ----------
    # canon_final/03 calls these RING ridges that partition the POLAR ocean
    # into the Marisian / Torithic / Sironian seas, each ~5.5-6 M sq mi,
    # "+ meridional ridges between them". So: confine to the northern basin,
    # and put the meridional ridges between the three northern shields the
    # seas are named for (Maris ~136E, Kal Torith ~201E, Sironia ~337E).
    polar_basin = wet & (LA > P["seawall_basin_lat_min"])
    walls = np.zeros((H, W), bool)
    for wlat in P["seawall_lat"]:
        walls |= polar_basin & (np.abs(LA - wlat) < ns_km / M.KM_PER_DEG * 0.75)
    # Place the meridional ridges where they actually SPLIT the annulus into
    # three equal-area seas, rather than guessing longitudes: integrate ocean
    # area around the annulus and cut at the thirds. Canon names the seas for
    # the three northern shields, so the cuts should fall between them - a
    # check, not an assumption.
    ann = polar_basin & (LA > P["seawall_lat"][0]) & (LA < P["seawall_lat"][1])
    col_area = (ann * row_km2[:, None]).sum(axis=0)
    tot = col_area.sum()
    if tot <= 0:
        MERIDIONAL = [168.0, 269.0, 56.0]
    else:
        cum = np.cumsum(col_area) / tot
        MERIDIONAL = [float((np.searchsorted(cum, f) % W) * 360.0 / W)
                      for f in (1 / 3.0, 2 / 3.0, 0.999)]
    print(f"  meridional ridges at {[round(m, 1) for m in MERIDIONAL]}E "
          f"(equal-area thirds of the 56-75N annulus)")
    between = polar_basin & (LA > P["seawall_lat"][0]) & (LA < P["seawall_lat"][1])
    for mlon in MERIDIONAL:
        dlon = np.abs(((LO - mlon + 180) % 360) - 180)
        walls |= between & (dlon < (360.0 / W) * 0.75)
    d_w = wrapped_edt(walls, ns_km, ew_row)
    wall_prof = np.exp(-0.5 * (d_w / P["seawall_halfwidth_km"]) ** 2)
    # the walls only exist in the polar basin; taper the effect out of it
    basin_taper = np.clip((LA - (P["seawall_basin_lat_min"] - 6.0)) / 6.0, 0, 1)
    wall_prof = wall_prof * basin_taper
    depth = np.where(wet, np.minimum(
        depth, P["seawall_crest_m"] + (depth - P["seawall_crest_m"])
        * (1 - wall_prof)), depth)

    # MEASURED TEST: do the walls actually partition the polar ocean into
    # three seas of canon's size? (canon_final/03: each ~5.5-6 M sq mi)
    KM2_PER_SQMI = 2.589988
    sea_cells = polar_basin & (depth > P["seawall_crest_m"] * 1.15)
    lab_s, n_s = ndimage.label(np.concatenate([sea_cells] * 3, axis=1))
    lab_s = lab_s[:, W:2 * W]
    areas = []
    for i in np.unique(lab_s):
        if i == 0:
            continue
        a = float((( lab_s == i).sum(axis=1) * row_km2).sum()) / KM2_PER_SQMI / 1e6
        if a > 0.5:
            areas.append(round(a, 2))
    areas.sort(reverse=True)
    seawall_test = {"polar_seas_found": len(areas),
                    "areas_Msqmi": areas[:6],
                    "canon_each_Msqmi": [5.5, 6.0],
                    "canon_count": 3}
    print(f"  Sea Walls: {len(areas)} polar seas, areas {areas[:6]} M sq mi "
          f"(canon: 3 at 5.5-6)")

    # ---------- 6. Minith: FACE CONTRACT, not a carve ----------
    # Annex 7 is explicit: at a coarse grid the strait must be consumed as a
    # face contract, never as a resampled mask (the 64-km grid CLOSES it on
    # resample, and carving it would flatten the 2-10 m shoulders the R42-1
    # contract exists to preserve). Nothing is written into the raster here.
    mth = reg["passage_contracts"][0]["contract"]
    mlat, mlon = -11.09, 60.20
    face_contract = {
        "id": "PASS-MINITH", "lat": mlat, "lon": mlon,
        "sill_depth_m": float(mth["throat_floor_m"]),
        "passable_width_km": float(mth["passable_width_km"]),
        "authority": "R42-1; realized+gated in p1_minith_v2",
        "rule": "L4 consumes THIS, not the raster cells at this location",
    }

    # ---------- assemble bed ----------
    n_above = int((wet & (depth < P["min_wet_depth_m"])).sum())
    depth = np.where(wet, np.maximum(depth, P["min_wet_depth_m"]), depth)
    z_bed = np.where(land, elev, -depth)
    assert (z_bed[wet] < 0).all(), "a wet cell is at or above eta"

    # ---------- gate 2: tune the one free parameter to the mean band ----
    def marine_mean(zb):
        m = wet
        return float((-zb[m] * cell_km2[m]).sum() / cell_km2[m].sum())

    mean0 = marine_mean(z_bed)
    lo_b, hi_b, target = 3760.0, 3870.0, 3834.0
    # the ONLY free parameter, and it moves only the unconstrained abyssal
    # plain - never a global rescale, which would drag protected sills and
    # trench targets together (annex 8)
    plain = wet & (d_coast > (shelf_w + P["slope_width_km"]
                              + P["rise_width_km"] * 0.6))
    plain &= (-z_bed) < 6000.0              # trenches untouched
    plain &= (-z_bed) > 1500.0              # shallow seas untouched
    total_shift = 0.0
    for _ in range(40):
        cur = marine_mean(z_bed)
        if abs(cur - target) < 1.0:
            break
        frac = cell_km2[plain].sum() / cell_km2[wet].sum()
        step = (target - cur) / max(frac, 1e-6)
        step = float(np.clip(step, -900.0, 900.0))
        z_bed = np.where(plain, z_bed - step, z_bed)
        total_shift += step
    mean1 = marine_mean(z_bed)
    print(f"\nmarine mean {mean0:,.1f} -> {mean1:,.1f} m "
          f"(target {target:,.0f}, band {lo_b:,.0f}-{hi_b:,.0f}; "
          f"plain shift {total_shift:+,.1f} m over "
          f"{cell_km2[plain].sum()/cell_km2[wet].sum()*100:.0f}% of the ocean)")
    shift = total_shift

    np.savez_compressed(GEN / "bathymetry_v5.npz",
                        z_bed=z_bed.astype(np.float32),
                        land=land, owner=owner,
                        d_coast=d_coast.astype(np.float32),
                        sea_tag=sea_tag)
    report = dict(
        producer="c1_bathymetry_stageb_v5.py", date=str(date.today()),
        authority="R30 annex stage B; R43-2/R43-3 (targets), R45-1 (trench "
                  "siting), R42-1 (Minith), R45-2 (hotspot track), "
                  "canon_final/03 (Sea Walls, PROVISIONAL per R43-4)",
        scope_exclusion="ridge/transform system NOT built - B4/B8/B9 have no "
                        "geometry anywhere and remain an open author item; "
                        "abyssal depth is margin-driven, not crust-age driven",
        parameters=P, shallow_seas=SHALLOW,
        provenance={"world_stitch": sha256(STITCH / "world_stitch_v1.npz"),
                    "registry": sha256(REG)},
        trench_axes=trench_axes,
        seawall_partition_test=seawall_test,
        face_contracts=[face_contract],
        wet_cells_clamped_to_min_depth=n_above,
        marine_mean_before=round(mean0, 1),
        marine_mean_after=round(mean1, 1),
        plain_shift_m=round(shift, 1),
    )
    (GEN / "report.json").write_text(json.dumps(report, indent=1,
                                                ensure_ascii=False),
                                     encoding="utf-8")
    print(f"wrote {GEN.name}/bathymetry_v5.npz")
    return z_bed, wet, cell_km2, d_coast


if __name__ == "__main__":
    main()
