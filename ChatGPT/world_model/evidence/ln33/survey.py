"""Find latitude-correct 50 m interior continuations of north- and south-facing plains."""
import argparse
from collections import Counter
import os
from pathlib import Path
import numpy as np
from scipy import ndimage
from world_model import lp_mega_rivers
from world_model.evidence.la33.survey import geography_inputs,sphere,km
from world_model.obligations import declared
from world_model.safe_io import load_json
import cearoi_metric_v1 as planet
from location import HERE,EV,WHOLE,POLICY,write


def main(out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',WHOLE,root=data)
    store=Path(load_json(POLICY)['destination'])
    cls,lake,ocean,tr,accepted,fronts,sources,owned,graph,faces,tree=geography_inputs(data,store,west=False)
    west=load_json(EV/'la33/survey_r1/out/CONTACTS.json')['contacts']
    for c in west:
        a,b,e,f=c['owner'];owned[a:e,b:f]=True
    contacts=[];skipped=Counter()
    for block in sorted({r['source']['block'] for r in fronts}):
        group=accepted.blocks[tuple(map(int,block.split('/')))]
        top,left,bottom,right=group['bbox_yx']
        eligible=accepted.window(group['bbox_yx'])[0]['accepted_level_plain']
        y,x,ye,xe=[max(0,top-2),max(0,left-2),min(WHOLE[2],bottom+2),min(WHOLE[3],right+2)]
        guides=lp_mega_rivers.window(graph,[y,x,ye,xe])[0]['mega_river_guide'] != 0
        owned[y:ye,x:xe] |=ndimage.binary_dilation(guides,structure=np.ones((3,3),bool))
        yy,xx=np.mgrid[y:ye,x:xe]
        distances=km(tree.query(sphere(tr,yy,xx))[0])
        for front in (r for r in fronts if r['source']['block']==block):
            s=sources[front['id']];a,b,c,d=s['native_bbox']
            assert front['owner_box']==[a,b,c,d]
            north=front['source']['shore']=='N'
            step=1 if north else -1
            beg=c if north else a-1
            count=0;stop='signed plain boundary'
            for row in range(beg,bottom if north else top-1,step):
                if not eligible[row-top,b-left:d-left].all():break
                if owned[row,b:d].any():
                    stop='existing terrain, a reserved feature or west-draining ownership'
                    break
                if np.any(distances[row-y,b-x-1:d-x+1] < distances[row-step-y,b-x-1:d-x+1]-1.e-9):
                    stop='the nearer coastal receiving direction changes'
                    break
                # An installed parallel pitch can exceed 50 m as the grid extends equatorward.
                latbounds=tr.latlon(np.asarray([row-.5,row+.5]),float(b))[0]
                maxcos=1. if min(latbounds)<=0<=max(latbounds) else np.cos(np.radians(np.min(abs(latbounds))))
                if s['frame']['dlon_deg']*1000*planet.KM_PER_DEG*maxcos>50.000001:
                    stop='a different grid subdivision is needed for 50 m at this latitude'
                    break
                count+=1
            sy,sx=front['source_spec']['subdivision_yx']
            if count*sy<93:
                skipped[stop]+=1
                continue
            box=[c,b,c+count,d] if north else [a-count,b,a,d]
            i,j,k,l=box
            assert (cls[i:k,j:l]==12).all() and (lake[i:k,j:l]==0).all()
            owned[i:k,j:l]=True
            support=np.round(distances[i-y-1:k-y+1,j-x-1:l-x+1],9)
            contacts.append(dict(id=front['id'],block=block,shore='N' if north else 'S',source=s,coast=front['source'],
                owner=box,sub=[sy,sx],coast_km=support.tolist(),stopping=stop))
    contacts.sort(key=lambda r:(r['block'],r['id']))
    write(out/'CONTACTS.json',dict(registry=declared.record()['registry_sha256'],prior_fronts=len(fronts),contacts=contacts,
        excluded=skipped,western_parcels_reserved=len(west),connected_ocean_cells=ocean.component_cells,coast_faces=len(faces),
        candidate_samples=sum((c['owner'][2]-c['owner'][0])*(c['owner'][3]-c['owner'][1])*c['sub'][0]*c['sub'][1] for c in contacts)))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.out)
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
