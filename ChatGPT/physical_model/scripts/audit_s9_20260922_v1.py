"""Read-only S9 audit probes; writes evidence only into ChatGPT/. No production solve.

Source formulas: c1_l4_ocean_repointed_v1.py (embedding, resampling, drag),
c1_l5_winds_v1.py (prescribed winds), cearoi_metric_v1.py (sphere and frame).
These are measurements of existing artifacts, not a new physical model.
"""
from pathlib import Path
import ast
import collections
import csv
import hashlib
import json
import os
import re
import sys
import time
import zipfile

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "ChatGPT/physical_model/outputs/s9_audit_20260922_01"
RF = ROOT / "v3_new_world/modeling/intermediates/rf1"
OUT.mkdir(parents=True, exist_ok=False)
t0 = time.time()
errors = []
inventory = []
topics = {
    "climate_goals": r"habitabil|comfort|true.desert|13\.9|0\.5.{0,5}3.?%",
    "deliverables": r"globe|orthographic|L8|L9|seasonal|feedback",
    "dependency_risks": r"l4_ocean_v13|north_basins_v13|616\.5|TILT\s*=\s*21|B_sea|A_OLR",
}
hits = {k: [] for k in topics}
counts = collections.Counter()
sizes = collections.Counter()
scanned_text = []
for base, dirs, files in os.walk(ROOT, onerror=lambda e: errors.append(str(e))):
    for name in files:
        p = Path(base) / name
        rel = p.relative_to(ROOT).as_posix()
        if p.is_relative_to(OUT):
            continue
        try:
            st = p.stat()
            top = rel.split('/')[0] if '/' in rel else '(root)'
            inventory.append((rel, st.st_size, st.st_mtime_ns))
            counts[top] += 1
            sizes[top] += st.st_size
            if p.suffix.lower() in {'.md', '.py', '.json', '.txt', '.html', '.js', '.toml', '.yml', '.yaml', '.sh'} and st.st_size < 4_000_000 and not any(x in p.parts for x in ('.git', '.python-packages', 'node_modules', '__pycache__')):
                body = p.read_text(encoding='utf-8-sig', errors='replace')
                scanned_text.append(rel)
                for topic, pattern in topics.items():
                    selected = [(i, line[:600]) for i, line in enumerate(body.splitlines(), 1) if re.search(pattern, line, re.I)]
                    if selected:
                        hits[topic].append({'file': rel, 'count': len(selected), 'lines': selected[:12]})
        except (OSError, ValueError) as e:
            errors.append(f'{rel}: {e}')
with (OUT / 'inventory.csv').open('x', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['path', 'bytes', 'mtime_ns'])
    w.writerows(inventory)
(OUT / 'search_hits.json').write_text(json.dumps(hits, indent=2, ensure_ascii=False), encoding='utf-8')
(OUT / 'scanned_text_files.json').write_text(json.dumps(scanned_text, indent=2), encoding='utf-8')

evidence = {'scope': {'files': len(inventory), 'bytes': sum(sizes.values()), 'text_files_scanned': len(scanned_text), 'counts_by_root': dict(counts), 'bytes_by_root': dict(sizes), 'errors': errors}, 'environment': {'python': sys.version, 'numpy': np.__version__}}

def desc(p):
    with np.load(p, allow_pickle=False) as z:
        return {k: {'shape': list(z[k].shape), 'dtype': str(z[k].dtype)} for k in z.files}

def down(a):
    return np.asarray(Image.fromarray(np.asarray(a, np.float32)).resize((1312, 656), Image.Resampling.BOX), np.float64)

def embed(a, north, south):
    n = round((90 - 84.375) * a.shape[0] / (2 * 84.375))
    return np.vstack([np.full((n, a.shape[1]), north, a.dtype), a, np.full((n, a.shape[1]), south, a.dtype)])

bp = RF / 'bathymetry_20260921_v5/bathymetry_v5.npz'
sp = RF / 'world_stitch_20260921_v1/world_stitch_v1.npz'
wp = RF / 'l5_winds_20260921_v1/l5_winds_v1.npz'
evidence['array_schemas'] = {str(p.relative_to(ROOT)): desc(p) for p in (bp, sp, wp)}
with np.load(bp, allow_pickle=False) as z:
    land_w, bed = z['land'], z['z_bed'].astype(float)
    extras = {k: z[k] for k in z.files if k not in ('land', 'z_bed')}
with np.load(sp, allow_pickle=False) as z:
    land_st = z['land']
    owners = z['owner']
evidence['bed_land_equals_stitch'] = bool(np.array_equal(land_w, land_st))
R = 10509.0
edge = np.radians(np.linspace(84.375, -84.375, land_w.shape[0] + 1))
rowarea = R**2 * np.radians(360 / land_w.shape[1]) * (np.sin(edge[:-1]) - np.sin(edge[1:]))
wetarea = ((~land_w).sum(1) * rowarea).sum()
mean_depth = (-bed * (~land_w) * rowarea[:, None]).sum() / wetarea
sphere_area = 4 * np.pi * R**2
evidence['area_and_depth'] = {'radius_km': R, 'sphere_km2': sphere_area, 'stitch_land_pct_sphere': float((land_w.sum(1) * rowarea).sum() / sphere_area * 100), 'mean_depth_m': float(mean_depth), 'min_bed_m': float(bed[~land_w].min()), 'cap_area_km2': float(2*np.pi*R**2*(1-np.sin(np.radians(84.375))))}
lf = embed(land_w.astype(np.float32), 0, 1)
bf = embed(bed, -4000, 500)
land = down(lf) > .5
H = np.clip(-down(bf), 100, 12000)
r = .0043 / H + 2e-7
ratios = []
wetdepth = []
facecount = 0
for di, dj in ((0,1),(0,-1),(1,0),(-1,0)):
    adjacent_wet = np.roll(~land, (-di,-dj), (0,1))
    adjacent_r = np.roll(r, (-di,-dj), (0,1))
    mask = land & adjacent_wet
    if di == -1: mask[0] = False
    if di == 1: mask[-1] = False
    ratios.append(r[mask] / adjacent_r[mask])
    wetdepth.append(np.roll(H,(-di,-dj),(0,1))[mask])
    facecount += int(mask.sum())
ratio = np.concatenate(ratios)
evidence['port_island_friction_probe'] = {'definition': 'r(land-side i,j), used by port island row, divided by r(wet-side ii,jj), used by original v20 island row; all shoreline faces before size filtering', 'shore_faces': facecount, 'ratio_percentiles_0_50_90_99_100': np.percentile(ratio,[0,50,90,99,100]).tolist(), 'faces_ratio_gt2': int((ratio > 2).sum()), 'faces_ratio_gt10': int((ratio > 10).sum())}
lat = np.linspace(90-90/656,-90+90/656,656)
i = int(np.argmin(abs(lat + 11.09)))
j = int(np.floor(60.2/360*1312))
evidence['minith_port_cell'] = {'row': i, 'col': j, 'lat': float(lat[i]), 'lon': float((j+.5)*360/1312), 'land': bool(land[i,j]), 'clipped_depth_m': float(H[i,j]), 'land_window_9x9': land[i-4:i+5,j-4:j+5].astype(int).tolist(), 'note': 'Point sample only; not a complete passage connectivity measurement.'}
polar = json.loads((RF / 'polnaria_world_20260919_v3/report.json').read_text())
cap = evidence['area_and_depth']['cap_area_km2']
evidence['polar_embed'] = {'full_south_cap_land_km2': cap, 'cited_native_offgrid_land_km2': polar['off_grid_land_area_km2'], 'extra_land_km2': cap - polar['off_grid_land_area_km2'], 'source_report_input_generation': polar['inputs'], 'source_rows': land_w.shape[0], 'padded_rows': lf.shape[0], 'north_fill_depth_m': 4000, 'south_fill_height_m': 500}

src = ROOT/'v3_new_world/modeling/scripts/c1_l5_winds_v1.py'
tree = ast.parse(src.read_text())
fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'zonal_wind')
env = {'np': np, 'WIND': {'trade_peak_ms':8.,'trade_lat':11.,'trade_width':11.,'westerly_peak_ms':12.5,'westerly_lat':42.5,'westerly_width':12.5,'polar_peak_ms':5.,'polar_lat':74.,'polar_width':9.,'itcz_migration_deg':13.}}
exec(compile(ast.Module(body=[fn], type_ignores=[]), str(src), 'exec'), env)
with np.load(wp) as z:
    windlat, ua = z['lat'], z['u_annual']
    recomputed = env['zonal_wind'](windlat)
    season_average = sum(z['u_'+s] for s in ('N_summer_solstice','N_winter_solstice','equinox_spring','equinox_autumn'))/4
evidence['winds_probe'] = {'stored_u_reproduced_max_abs_error': float(abs(ua-recomputed).max()), 'zonal_wind_function_references': sorted({n.id for n in ast.walk(fn) if isinstance(n, ast.Name)}), 'rho_used':1.225*1.15,'rho_v3_authoritative':1.435,'stress_density_relative_error_pct':((1.225*1.15)/1.435-1)*100, 'max_abs_annual_vs_four_snapshot_average_ms':float(abs(ua-season_average).max())}

audit_sources = [ROOT/'CEAROI_S9_SESSION_RECORD_2026-09-22.md', ROOT/'CEAROI_CURRENT_STATE_MANIFEST.md', ROOT/'prompts/CEAROI_MASTER_PROMPT_physical.md', ROOT/'v3_new_world/modeling/scripts/c1_l4_ocean_repointed_v1.py', src, ROOT/'v3_new_world/modeling/scripts/c1_bathymetry_stageb_v5.py', ROOT/'modeling/cearoi_model/scripts/l4_ocean_v20_islands.py', ROOT/'modeling/cearoi_model/scripts/l4_thermocline_v20.py', bp, sp, wp]
evidence['sha256'] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in audit_sources}
evidence['elapsed_s'] = time.time()-t0
(OUT/'evidence.json').write_text(json.dumps(evidence,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(evidence,indent=2,ensure_ascii=True))
