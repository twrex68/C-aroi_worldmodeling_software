"""Next scratch inventory: select a whole unit inside the requested district.
Reuse v2's complete-group selection, not a clipped district-shaped watershed.
The mixed maximum v2 remains evidence. A required district is an explicit
bounded-pilot selection parameter, not a generic taxonomy fallback.
"""
from pathlib import Path
import ast,hashlib
HERE=Path(__file__).resolve().parents[1]
PARENT='41af50d3f0d436e18999ad53383b61212c4633b1185e641c720687f602b76c40'


def render():
    raw=(HERE/'_scratch/tributary_inventory_20261031_v2.py').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PARENT:raise ValueError('changed parent inventory')
    s=raw.decode('utf-8').replace("    ap.add_argument('--halo-km'", "    ap.add_argument('--required-district',required=True,type=int)\n    ap.add_argument('--halo-km'",1)
    s=s.replace('        candidates=[]', '''        district_data=D.load_districts(slug,purpose='terrain')
        district_full=F.blocks_to_px(district_data['district'],h,w)
        foreign=np.cumsum(np.bincount(labels,weights=(district_full.ravel()[inside]!=a.required_district).astype(int),minlength=count))
        candidates=[]''',1)
    s=s.replace("'fine_cells':fine_count}","'fine_cells':fine_count,'off_district_cells':int(foreign[i])}")
    s=s.replace("if r['fine_cells']<=3_000_000]","if r['fine_cells']<=3_000_000 and r['off_district_cells']==0]")
    ast.parse(s)
    return s.encode('utf-8')


if __name__=='__main__':
    raw=render();p=HERE/'_scratch/tributary_inventory_20261031_v3.py'
    if p.exists():
        if p.read_bytes()!=raw:raise ValueError('preserve different inventory')
    else:
        with p.open('xb') as f:f.write(raw)
    print(p.name,hashlib.sha256(raw).hexdigest())
