from pathlib import Path
import argparse,os,sys,json,csv
import numpy as np
from world_model.obligations import declared
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path)
args=ap.parse_args()
out=args.out
out.mkdir()
D=Path(__file__).resolve().parent
W=D.parents[1]
R=Path(os.environ['CEAROI_ROOT'])
RF=R/'v3_new_world/modeling/intermediates/rf1'
declared.require_inside('lp',[0,0,7572,8192],root=R)
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,obj): (out/p).write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf-8')
if out.parent.name.startswith('probe'):
    import importlib.util
    report={}
    for name in ['lp_rf1_masks.npz','districts_20260920_v9/lp_districts.npz','basin_inventory2_20261004_w1_lp/lp_depression_labels.npz']:
        if (RF/name).exists():
            with np.load(RF/name) as z:report[name]=z.files
    report['libs']=[k for k in ['cv2','skimage','PIL','reportlab','shapely','odf','scipy','matplotlib'] if importlib.util.find_spec(k)]
    save('PROBE.json',report)
    sys.exit()

import traceback
sys.excepthook=lambda a,b,c:(out/'FAILURE.txt').write_text(''.join(traceback.format_exception(a,b,c)),encoding='utf8')
exec(compile((D/'checkink_r1_trace.py').read_text(encoding='utf8'),str(D/'checkink_r1_trace.py'),'exec'))


