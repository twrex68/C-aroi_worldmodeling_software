"""Verify saved GSI protocol PNGs and report coverage without source admission.
REUSE CHECK: raw ZIP identity/readback follows readback_source_sample_20261110;
the small GSI codec implements the documented format, with independent tests.
"""
from pathlib import Path
import hashlib,json,os,sys,zipfile
import numpy as np
from world_model.gsi_dem_v1 import decode_elevation_png
import world_model.gsi_dem_v1 as codec
root=Path(__file__).resolve().parents[4]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
cfg=read(Path(sys.argv[1]));campaign=root/cfg['campaign'];out=campaign/'out';out.mkdir();(campaign/'work').mkdir()
acq=root/cfg['acquisition'];manifest=read(acq/'manifest.json');archive=acq/'raw_gis_assets.zip'
assert manifest['download_complete'] and hashlib.sha256(archive.read_bytes()).hexdigest()==manifest['archive_sha256']
samples={r['id']:r for r in read(acq.parent/'PREFLIGHT.json')['samples']};rows=[]
with zipfile.ZipFile(archive) as z:
    assert set(z.namelist())=={a['member'] for a in manifest['assets']}
    for asset in manifest['assets']:
        raw=z.read(asset['member']);assert hashlib.sha256(raw).hexdigest()==asset['sha256']
        a=decode_elevation_png(raw);valid=np.isfinite(a)
        path=out/(asset['id']+'.npz')
        with path.open('xb') as f:np.savez_compressed(f,height_m=a);f.flush();os.fsync(f.fileno())
        with np.load(path) as saved:assert np.array_equal(saved['height_m'],a,equal_nan=True)
        rows.append(dict(sample=samples[asset['id']],valid_cells=int(valid.sum()),missing_cells=int((~valid).sum()),
            min_m=float(a[valid].min()) if valid.any() else None,max_m=float(a[valid].max()) if valid.any() else None,
            raw_sha256=asset['sha256'],saved_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),saved_array_equal=True))
result=dict(status='GSI_ISOLATED_TILE_READBACK_NOT_ELIGIBILITY',archive_sha256=manifest['archive_sha256'],
    codec_sha256=hashlib.sha256(Path(codec.__file__).read_bytes()).hexdigest(),tiles=rows,
    eligible=False,full_footprint=False,mask_round_held=True,limitations=cfg['limitations'])
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
assert read(out/'READBACK.json')==result
print(json.dumps([dict(id=r['sample']['id'],valid=r['valid_cells'],missing=r['missing_cells']) for r in rows]))
