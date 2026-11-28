"""Trace candidate eastern continuations on the original 50 m grid; count the completed source only once."""
import argparse,json,os,traceback
from collections import Counter
from pathlib import Path
import numpy as np
from scipy import ndimage
from world_model import lp_mega_rivers
from world_model.evidence.la33.survey import geography_inputs,sphere,km
from world_model.evidence.la33.location import EV,WHOLE,POLICY,write
from world_model.evidence.la33.corridors import main as screen_rivers
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity

def main(out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',WHOLE,root=root)
    store=Path(load_json(POLICY)['destination'])
    cls,lake,grade,tr,signed,_,_,owned,graph,faces,tree=geography_inputs(root,store,west=True,legacy_east_separate=True)
    for rnd in ('la33','ln33'):
        for s in load_json(EV/rnd/'survey_r1/out/CONTACTS.json')['contacts']:
            a,b,c,d=s['owner'];owned[a:c,b:d]=True
    prev=load_json(EV/'co28/plan_r1/out/TILES.json')['tiles']
    oldboxes={s['id']:s['native_bbox'] for s in prev}
    oldnumber={s['id']:i+1 for i,s in enumerate(prev)}
    historical=np.zeros(owned.shape,np.uint16)
    for name,(a,b,c,d) in oldboxes.items():historical[a:c,b:d]=oldnumber[name]
    rows={}
    for mf in sorted((store/'releases').glob('coastal-plain-*.json')):
        record=load_json(mf);ct=record['summary'].get('catalog')
        if not ct:continue
        for row in load_json(store/ct):
            name=row['tile']
            if name not in oldboxes:continue
            sources=[f for f in record['files'] if '/'+name+'/journal/blobs/' in f]
            if len(sources)==1:
                rows[name]=dict(**row,manifest=mf.name,blob=sources[0],identity=record['files'][sources[0]])
    origin=np.array(tr.latlon(0.,0.))
    latstep=np.array(tr.latlon(1.,0.))-origin;lonstep=np.array(tr.latlon(0.,1.))-origin
    assert abs(latstep[1])+abs(lonstep[0])<1.e-10
    requests=[];reasons=Counter();blocks={}
    for name,r in sorted(rows.items()):
        block=r['block'];frame=r['frame'];a,b,c,d=oldboxes[name]
        if block not in blocks:
            bb=signed.blocks[tuple(map(int,block.split('/')))]['bbox_yx'];top,left,bottom,right=bb
            plain=signed.window(bb)[0]['accepted_level_plain']
            ex=[top-2,left-2,bottom+2,right+2];y,x,ye,xe=ex
            yy,xx=np.mgrid[y:ye,x:xe]
            dist=km(tree.query(sphere(tr,yy,xx))[0])
            guides=ndimage.binary_dilation(lp_mega_rivers.window(graph,ex)[0]['mega_river_guide']!=0,structure=np.ones((3,3),bool))
            blocks[block]=(bb,plain,ex,dist,guides)
        bb,plain,ex,dist,guides=blocks[block];top,left,bottom,right=bb;y,x,ye,xe=ex
        lat=frame['lat_n']-(np.arange(frame['H'])+.5)*frame['dlat_deg']
        iy=(lat-origin[0])/latstep[0];iy0=np.floor(iy+.5).astype(int)
        first=frame['lon_w']-.5*frame['dlon_deg']
        sx=frame['dlon_deg']/lonstep[1]
        front=(first-origin[1])/lonstep[1];maximum=int(np.ceil((front-left+1.)/sx))
        xx=front-np.arange(maximum)*sx;ix0=np.floor(xx+.5).astype(int)
        span=0;stop='signed plain boundary'
        for col in np.unique(ix0)[::-1]:
            if col<left:break
            if not plain[iy0-top,col-left].all():break
            if owned[iy0,col].any() or np.any((historical[iy0,col]!=0)&(historical[iy0,col]!=oldnumber[name])):stop='another owner or special terrain';break
            if np.any(cls[iy0,col]!=12) or np.any(lake[iy0,col]) or guides[iy0-y,col-x].any():stop='mapped water or special relief';break
            if np.any(dist[iy0-y,col-x]<dist[iy0-y,col+1-x]-1.e-8):stop='coastal grade changes direction';break
            span+=int(np.count_nonzero(ix0==col))
        if span<95:reasons[stop]+=1;continue
        ix=ix0[:span];aa,cc=int(iy0.min()),int(iy0.max()+1);bbx,dd=int(ix.min()),int(ix.max()+1)
        owned[aa:cc,bbx:dd]=True
        r=dict(r);r['native_bbox']=oldboxes[name]
        requests.append(dict(id=name,shore='E',block=block,source=r,owner=[aa,bbx,cc,dd],fine_samples=span*len(lat),
                width=span,height=len(lat),fine_x=[float(front),float(sx)],fine_y=[float(iy[0]),float(iy[1]-iy[0])],
                coast_km=np.round(dist[aa-y-1:cc-y+1,bbx-x-1:dd-x+1],9).tolist(),stopping=stop))
    write(out/'CONTACTS.json',dict(registry=declared.record()['registry_sha256'],signed_originals=len(rows),eligible=len(requests),
            candidate_samples=sum(s['fine_samples'] for s in requests),excluded=reasons,contacts=requests))
    screen_rivers(out,plan=out/'CONTACTS.json')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
