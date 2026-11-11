"""Read the official large municipal DTM link table with an explicit bound."""
from pathlib import Path
import json,hashlib
from c1_etopo_windows_v10 import verified_windows_response
R=Path(__file__).resolve().parents[4];O=R/'ChatGPT/world_model/evidence/LP_R04_20261025/district_salzburg_table_20261110/out';O.mkdir();O.with_name('work').mkdir()
url='https://www.salzburg.gv.at/api5/datalinq/select/vektorpublik@alsdownload@alsdownload?_f=json&_id=collection&_orderby='
try:
    with verified_windows_response(url,64*2**20,O/'native_https') as f:f.read(1)
    p=O/'native_https/response.bin';j=json.loads(p.read_bytes());html=j.get('html','')
    (O/'table.html').write_text(html,encoding='utf-8')
    report=dict(url=url,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),fields=list(j),success=j.get('success'))
except Exception as e:report=dict(url=url,failure=repr(e))
(O/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
