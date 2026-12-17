from pathlib import Path
import hashlib
import numpy as np
from scipy import ndimage as nd
from world_model.production_research.channel_network import forest,connected_surface,tributaries
from world_model.production_research.rolling_divides import sculpt
from world_model.production_research.valley_landscape import landscape, fabric
from world_model.production_research.tributary_quality import StraightTributary,check_forest

D=Path(__file__).parent
margin=240
crop=np.s_[margin:-margin,margin:-margin]


def build(z,valid,site,box,root,save,out):
    # Reuse the exact 64 km input after rolling divides, before channel grading.
    source=D/'build_r1/out/REJECTED.npz'
    assert hashlib.sha256(source.read_bytes()).hexdigest()=='04340ff455628a1d0e83aaa8541b653e50aec9b66b89fd6db2077e74b4bc6f9f'
    with np.load(source) as f:
        aux={k:f[k] for k in f.files if k!='ground'}
    h=aux['proposal']
    seeds=aux['wet']|aux['edge']
    inside=np.ones_like(seeds)
    edit=~seeds
    start=np.zeros_like(seeds)
    try:
        new,info=tributaries(h,h,inside,seeds,edit,start,50.)
    except ValueError as err:
        save('HELD.json',getattr(err,'runs',[str(err)]))
        np.savez_compressed(out/'REJECTED.npz',ground=err.diagnostic_surface,**aux)
        raise
    links,counts,_=forest(new,inside,seeds)
    donors=np.flatnonzero((counts>=400)&~seeds.ravel())
    save('CHANNEL.json',info)
    return dict(ground=new,watershed=inside,donors=donors,
                receivers=links[donors],counts=counts[donors],**aux)
