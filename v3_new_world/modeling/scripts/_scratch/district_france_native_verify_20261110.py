"""Independently verify the manual ASCII reader against GDAL on original bytes."""
from pathlib import Path
import json,hashlib,subprocess,shutil,traceback,io
import numpy as np
import rasterio
from rasterio.io import MemoryFile
from rasterio.transform import from_origin
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025';OUT=B/'district_france_native_verify_20261110/out';OUT.mkdir();WORK=OUT.with_name('work');WORK.mkdir()
try:
    reports=json.loads((B/'district_france_mainland_samples_p0_20261110/out/NATIVE_TILES.json').read_text(encoding='utf-8'));r=reports[0];tile=r['native_tiles'][0];archive=ROOT/r['archive']
    with archive.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==r['archive_sha256']
    proc=subprocess.run([shutil.which('tar.exe'),'-xOf',str(archive),tile['member']],capture_output=True,timeout=140);assert proc.returncode==0;raw=proc.stdout;assert len(raw)<32*2**20
    digest=hashlib.sha256(raw).hexdigest();assert digest==tile['sha256'],'Original member hash differs from streamed-parser record'
    lines=raw.splitlines();fields={s.split()[0].decode().lower():float(s.split()[1]) for s in lines[:6]};nx,ny=int(fields['ncols']),int(fields['nrows']);a=np.loadtxt(io.BytesIO(b'\n'.join(lines[6:])),dtype='float32');assert a.shape==(ny,nx)
    step=fields['cellsize'];left=fields.get('xllcorner',fields.get('xllcenter',0)-step/2);bottom=fields.get('yllcorner',fields.get('yllcenter',0)-step/2);tr=from_origin(left,bottom+ny*step,step,step)
    with MemoryFile(raw,filename='original.asc') as mem,mem.open() as ds:
        other=ds.read(1);result=dict(passed=bool(np.array_equal(a,other) and ds.transform==tr and ds.nodata==fields['nodata_value']),member=tile['member'],archive_sha256=r['archive_sha256'],original_member_sha256=digest,cells=a.size,numeric_bit_exact=bool(np.array_equal(a,other)),transform_equal=ds.transform==tr,nodata_equal=ds.nodata==fields['nodata_value'],manual_transform=list(tr),gdal_transform=list(ds.transform),layouts=0,terrain_attempts=0)
    (OUT/'REPORT.json').write_text(json.dumps(result,indent=2),encoding='utf-8');assert result['passed']
except Exception:
    (WORK/'failure.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
