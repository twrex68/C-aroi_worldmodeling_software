"""Check which original marine samples contact each reconstructed port on its seaward face."""
import argparse,json,os
from pathlib import Path
import numpy as np
from scipy import ndimage
from world_model.obligations import declared
from world_model.safe_io import load_json
HERE=Path(__file__).resolve().parent
def main(out):
    audit=load_json(HERE/'check_r1/out/CHECK.json')
    rows=[]
    for r in audit['tiles']:
        declared.require_inside('lp',r['native_bbox'],root=Path(os.environ['CEAROI_ROOT']))
        with np.load(HERE.parents[3]/r['blob'],allow_pickle=False) as z:
            sea=z['prior_connected_marine'];red=z['red_trunk_wet']
            row=int(np.where(z['along_km']==0)[0][0]);col=int(np.where(z['cross_km']==0)[0][0])
            mouth=red[row];ix=np.flatnonzero(mouth)
            d=ndimage.distance_transform_edt(~sea)*50.
            rows.append(dict(plate=r['plate'],trunk=r['signed']['trunk'],prior_marine_at_port_centre=bool(sea[row,col]),
                        preexisting_open_marine_immediately_seaward=int(sea[row-1,ix].sum()),port_sample_count=len(ix),
                        minimum_distance_to_preexisting_marine_across_port_m=float(d[row,ix].min()),mouth_centre_distance_to_preexisting_marine_m=float(d[row,col])))
    (out/'SHORE.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args();a.out.mkdir(parents=True,exist_ok=True);main(a.out)
