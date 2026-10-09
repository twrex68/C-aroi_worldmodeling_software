"""Tier 1 Item 3: named-basin lookup.
For each of 798 basins in L8:
- Centroid (lat, lon)
- Area (km²) and land cell count
- Peak discharge (m³/s) and its location (mouth)
- Endorheic vs exorheic
- Continent assignment (best-effort match against canon continents by bbox)
- Rank by peak discharge

Provides `basin_registry.json` that query_location.py can consult.
"""
import numpy as np, os, time, json
from PIL import Image
from scipy import ndimage as ndi

t0 = time.time()
_home = os.path.expanduser("~")
BASE = f"{_home}/mnt/Cëaroi Worldbuilding"
DATA = f"{BASE}/reference/data-archive/v12"
PIPE = f"{DATA}/pipeline"
OUT = f"{PIPE}/l4_intermediates"
def log(m): print(f"[{time.time()-t0:6.1f}s] {m}", flush=True)

log("loading L8 hydrology + geometry")
d = np.load(f"{DATA}/l8_hydro_v12.npz")
land = np.load(f"{DATA}/g9_land_v3fix9.npy")
basins = d["basins"]
discharge = d["discharge"]
endorheic = d["endorheic"]
N_R, N_C = land.shape
LAT = np.linspace(90 - 90/N_R, -90 + 90/N_R, N_R)
LON = np.linspace(360/N_C/2, 360 - 360/N_C/2, N_C)

# Canon continents (rough bbox estimates from author descriptions and prior land-component analysis)
# lat range, lon range for each named continent
CANON_CONTINENTS = {
    # Front sheet (lon 0-154)
    "Lishan":         {"lat": ( 5,  55), "lon": ( 20,  85), "note": "western heartland"},
    "Palantine":      {"lat": ( 0,  55), "lon": ( 60, 105), "note": "eastern heartland, contains Carrand Sea"},
    "Kethara":        {"lat": (-40, -5), "lon": (130, 165), "note": "central-tropical"},
    "Kal_Ushar":      {"lat": ( 10, 50), "lon": (100, 160), "note": "small subtropical monsoon"},
    "Ulthwain":       {"lat": (-50, -20), "lon": (10,  75), "note": "SW half of southern landmass, west of Ridgeline"},
    "Arisca":         {"lat": (-50, -20), "lon": (75, 130), "note": "SE half of southern landmass"},
    # Back sheet (lon 154-360)
    "Karas_Guran":    {"lat": (-40, 25), "lon": (155, 220), "note": "eastern continent"},
    "Ela_Tarem":      {"lat": (-15, 15), "lon": (215, 260), "note": "hot-wet tropical, far east"},
    "Alturasia":      {"lat": ( 5, 50), "lon": (260, 330), "note": "arid, mostly endorheic"},
    "Third_Cont":     {"lat": (-45, 5), "lon": (270, 355), "note": "far-side third continent (unnamed east coast WBC region)"},
    # Northern polar-shield continents
    "Sironia":        {"lat": ( 50, 85), "lon": ( 0, 120), "note": "northern boreal shield"},
    "Maris":          {"lat": ( 50, 85), "lon": (120, 240), "note": "northern boreal shield"},
    "Kal_Torith":     {"lat": ( 50, 85), "lon": (240, 360), "note": "northern boreal shield"},
    # Southern polar continent
    "Polnaria":       {"lat": (-90, -55), "lon": (0, 360), "note": "southern ice-dome continent"},
}

def continent_for(lat, lon):
    """Best-effort assignment to canon continent by bounding box. Returns list of possible matches."""
    matches = []
    for name, box in CANON_CONTINENTS.items():
        lat_lo, lat_hi = box["lat"]
        lon_lo, lon_hi = box["lon"]
        if lat_lo <= lat <= lat_hi:
            if lon_lo <= (lon % 360) <= lon_hi:
                matches.append(name)
    return matches if matches else ["unknown"]

# ==== Compute per-basin stats ====
log("computing per-basin stats (798 basins)")
R_M = 6530.0 * 1.60934 * 1000
phi = np.deg2rad(LAT); cosp = np.cos(phi)
dx = R_M * cosp * (2*np.pi/N_C)   # m/cell at each lat
dy = R_M * (np.pi/N_R)
cell_area_km2 = (dx[:, None] * dy) / 1e6   # km²/cell, 2D

unique_basins = np.unique(basins)
unique_basins = unique_basins[unique_basins > 0]
log(f"unique basin IDs: {len(unique_basins)}")

# For efficiency: use ndimage measurements
mean_lat = ndi.mean(np.broadcast_to(LAT[:, None], basins.shape), basins, unique_basins)
mean_lon = ndi.mean(np.broadcast_to(LON[None, :], basins.shape), basins, unique_basins)
sum_area = ndi.sum(cell_area_km2, basins, unique_basins)
peak_disch = ndi.maximum(discharge, basins, unique_basins)
# Mouth: cell with peak discharge within basin
# For each basin find argmax discharge cell
log("finding basin mouths (peak discharge cell)")
mouth_indices = ndi.maximum_position(discharge, basins, unique_basins)

# Endorheic check: does basin overlap with endorheic mask?
endorheic_frac_per_basin = ndi.mean(endorheic.astype(np.float32), basins, unique_basins)

registry = []
for i, b_id in enumerate(unique_basins):
    b_id = int(b_id)
    lat_c = float(mean_lat[i])
    lon_c = float(mean_lon[i])
    area = float(sum_area[i])
    peak = float(peak_disch[i])
    mi, mj = mouth_indices[i]
    m_lat = float(LAT[mi]); m_lon = float(LON[mj])
    endo_frac = float(endorheic_frac_per_basin[i])
    is_endo = endo_frac > 0.1   # >10% of basin is endorheic
    continents = continent_for(lat_c, lon_c)
    registry.append({
        "id": b_id,
        "centroid_lat": round(lat_c, 2),
        "centroid_lon": round(lon_c, 2),
        "area_km2": round(area, 0),
        "peak_discharge_m3s": round(peak, 1),
        "mouth_lat": round(m_lat, 2),
        "mouth_lon": round(m_lon, 2),
        "endorheic": is_endo,
        "endorheic_fraction": round(endo_frac, 3),
        "continents": continents,
    })

# Sort by peak discharge desc
registry.sort(key=lambda r: -r["peak_discharge_m3s"])

log(f"registry built, top 15 by peak discharge:")
for r in registry[:15]:
    conts = "/".join(r["continents"])
    log(f"  #{r['id']:4d}: peak {r['peak_discharge_m3s']:8.0f} m³/s at ({r['mouth_lat']:5.1f}°, {r['mouth_lon']:5.1f}°) area={r['area_km2']:>10.0f} km², {conts}{' [endo]' if r['endorheic'] else ''}")

# Save registry as JSON
out_json = f"{PIPE}/basin_registry.json"
with open(out_json, "w") as f:
    json.dump({
        "count": len(registry),
        "continents_defined": {k: v for k, v in CANON_CONTINENTS.items()},
        "basins": registry,
    }, f, indent=2)
log(f"wrote {out_json} ({os.path.getsize(out_json)/1e3:.1f} KB)")

# Also save as compact npz for query tool
np.savez_compressed(f"{PIPE}/basin_registry.npz",
    basin_ids=np.array([r["id"] for r in registry], dtype=np.int32),
    centroid_lat=np.array([r["centroid_lat"] for r in registry], dtype=np.float32),
    centroid_lon=np.array([r["centroid_lon"] for r in registry], dtype=np.float32),
    area_km2=np.array([r["area_km2"] for r in registry], dtype=np.float64),
    peak_discharge=np.array([r["peak_discharge_m3s"] for r in registry], dtype=np.float64),
    mouth_lat=np.array([r["mouth_lat"] for r in registry], dtype=np.float32),
    mouth_lon=np.array([r["mouth_lon"] for r in registry], dtype=np.float32),
    endorheic=np.array([r["endorheic"] for r in registry], dtype=np.bool_),
    continents=np.array(["/".join(r["continents"]) for r in registry]))
log(f"wrote basin_registry.npz")

# Distribution
disch_by_endo = [r["peak_discharge_m3s"] for r in registry if r["endorheic"]]
disch_by_exo = [r["peak_discharge_m3s"] for r in registry if not r["endorheic"]]
log(f"exorheic basins: {len(disch_by_exo)}, endorheic: {len(disch_by_endo)}")
log(f"exorheic peak disch: median {np.median(disch_by_exo):.0f}, max {max(disch_by_exo):.0f}")
log(f"endorheic peak disch: median {np.median(disch_by_endo):.0f}, max {max(disch_by_endo):.0f}" if disch_by_endo else "")

# Continent distribution
from collections import Counter
cont_counter = Counter()
for r in registry:
    for c in r["continents"]:
        cont_counter[c] += 1
log("basins per continent (best-effort bbox match):")
for c, n in cont_counter.most_common():
    log(f"  {c:20s}: {n}")

log(f"TOTAL {time.time()-t0:.1f}s")
print("=== TIER 1 Item 3 (named basins) DONE ===")
