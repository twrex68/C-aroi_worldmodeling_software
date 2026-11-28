"""Native seven-site terrain referee on ordinary land outside the tributary margin."""
from pathlib import Path
import json,sys,os
import numpy as np
from scipy.ndimage import binary_dilation
from world_model.evidence.dl29.terrain import measured,profile
from world_model.obligations import declared
if __name__=='__main__':
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[2326,7128,2329,7133],root=root)
    p=Path(sys.argv[1])
    with np.load(p/'plain-check.npz') as data:z=data['actual'];reserved=data['exclude']
    fr=json.loads((p/'frame.json').read_text());limits=profile()['referee_ranges'];mask=binary_dilation(reserved,iterations=12)
    values,bad=measured(z,mask,fr,limits)
    (p/'plain-check.json').write_text(json.dumps(dict(measured=values,limits=limits,failures=bad,ordinary_referee_samples=int(np.count_nonzero(~mask[21:-21,21:-21]))),indent=2))
