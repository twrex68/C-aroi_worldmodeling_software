"""Inspect one official, footprint-intersecting OPW native archive before decoding."""
from pathlib import Path
import json,hashlib,zipfile
from c1_etopo_windows_v10 import verified_windows_response
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
O=B/'district_ireland_archive_probe_20261110/out';O.mkdir();O.with_name('work').mkdir()
url='https://gsi.geodata.gov.ie/downloads/LiDAR/OPW_NASC/OPW_42.zip'
try:
    with verified_windows_response(url,64*2**20,O/'native_https') as response:
        raw=response.read()
    p=O/'native_https/response.bin'
    assert p.read_bytes()==raw
    with zipfile.ZipFile(p) as z:
        members=[dict(name=i.filename,size=i.file_size,compressed=i.compress_size) for i in z.infolist()]
        text={i.filename:z.read(i).decode('utf-8',errors='replace')[:5000] for i in z.infolist() if i.file_size<100000 and i.filename.lower().endswith(('.txt','.prj','.xml'))}
    report=dict(url=url,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),members=members,metadata=text,probe_only=True)
except Exception as e:report=dict(url=url,failure=repr(e),probe_only=True)
(O/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
