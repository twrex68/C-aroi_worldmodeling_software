"""Bounded metadata preflight, reusing the frozen district snapshot and readbacks."""
from pathlib import Path
import argparse, hashlib, json, subprocess, sys, traceback

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def main():
    ap = argparse.ArgumentParser()
    for key in ('root', 'work', 'out'):
        ap.add_argument('--' + key, type=Path, required=True)
    a = ap.parse_args()
    a.work.mkdir(exist_ok=False)
    a.out.mkdir(exist_ok=False)
    sys.excepthook = lambda k,v,t: (a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)), encoding='utf-8')
    import clarabel, numpy, PIL
    b = a.root/'ChatGPT/world_model/evidence/LP_R04_20261025'
    ip = b/'district_inventory_20261110/out/INVENTORY.json'
    sp = b/'district_snapshot_r7_20261111/out/SNAPSHOT.json'
    inventory = {r['id']:r for r in read(ip)['rows']}
    rows = []
    for s in read(sp)['sources']:
        r = dict(inventory[s['id']])
        br = s.get('best_readback')
        r['retained'] = None
        if br:
            rp = a.root/br['path']
            assert sha(rp) == br['sha256'], str(rp)
            rr = read(rp)
            r['retained'] = {**br, 'readback_keys':list(rr), 'grid_exists':bool(br.get('grid') and (a.root/br['grid']).is_file())}
            for key in ('transform','shape','crs','bounds','bbox_wgs84','spacing_m','native_resolution_m','requested_resolution_m','limitations','sources','source_spacing_m','method'):
                if key in rr:
                    r['retained'][key] = rr[key]
        rows.append(r)
    gis = a.root/'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe'
    probe = subprocess.run([str(gis), '-B', '-c', 'import json,rasterio,pyproj; print(json.dumps(dict(rasterio=rasterio.__version__,pyproj=pyproj.__version__)))'], capture_output=True, text=True, check=True, timeout=15)
    result = dict(passed=True, scope='metadata and interpreter preflight only; no numeric source screen', inventory_sha256=sha(ip), snapshot_sha256=sha(sp), rows=rows,
                  project_environment=dict(clarabel=clarabel.__version__, numpy=numpy.__version__, pillow=PIL.__version__), gis_environment=json.loads(probe.stdout), new_download_bytes=0, new_layouts=0, terrain_attempts=0)
    p = a.out/'RETAINED_METADATA.json'
    p.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    assert read(p)['rows'] == rows
    print(json.dumps(dict(passed=True, rows=len(rows), numeric_grid_paths=sum(bool(r['retained'] and r['retained']['grid_exists']) for r in rows), bytes=p.stat().st_size)))

if __name__ == '__main__':
    main()
