"""Retained-source screen of the eight newly inspected Spanish aerial tiles.
Reuse existing cuts and raw-image registration. No new source admission.
"""
from pathlib import Path
import argparse,hashlib,json,sys,traceback
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from scipy.ndimage import distance_transform_edt,label,binary_erosion
from PIL import Image
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
rp=B/'a1_binding_remaining_20261112/out/REPORT.json';raw=read(rp);approval=read(B/'a1_binding_confirmation_20261112/out/APPROVAL.json')
boxes={'north_remaining':[(0,0,.62,1,1,'town/works and woody mosaic'),(0,0,.12,.23,.27,'western orchard block'),(0,.62,.15,.84,.45,'orchard/road mosaic'),(0,.38,.33,.49,.48,'pond/orchard block'),(1,.58,0,1,1,'eastern orchard/field mosaic held'),(1,.38,0,.57,.13,'northern orchard'),(1,0,.54,.23,.66,'western orchard'),(1,.4,.4,.6,.57,'roadside orchard'),(2,0,0,1,1,'river/settlement and pervasive orchard mosaic')],
 'east_remaining':[(0,0,0,.25,1,'western orchard mosaic'),(0,.75,0,1,1,'eastern orchard mosaic'),(0,0,.56,1,1,'southern town/orchards/works'),(0,.25,0,.5,.16,'northern orchard/pond mosaic'),(0,.34,.13,.48,.33,'river and wooded margin'),(1,0,0,1,1,'urban and orchard mosaic'),(2,0,0,1,1,'urban and orchard mosaic')],
 'west_upper':[(0,0,0,1,1,'engineered floodplain, estuary, settlement and salt/water works')],
 'west_lower':[(0,.4,0,1,.55,'dense small plots, settlement and altered ground'),(0,0,.79,.32,1,'urban/industrial southwest'),(0,.24,.69,.4,.83,'settlement/works corridor'),(0,.62,.5,.78,.65,'orchard/works mosaic'),(0,.48,.76,.58,.89,'roadside settlement') ]}
lines={'north_remaining':[(0,[(.82,0),(.75,.2),(.67,.35),(.52,.52),(.44,.64)]),(0,[(0,.75),(.2,.63),(.44,.65),(.6,.7)]),(1,[(.44,0),(.37,.2),(.45,.4),(.48,.6),(.49,1)])],
 'east_remaining':[(0,[(.26,.02),(.43,.13),(.54,.25),(.6,.4),(.74,.4)])],
 'west_upper':[],'west_lower':[(0,[(0,.26),(.3,.38),(.6,.5),(.85,.58),(1,.63)]),(0,[(0,.9),(.2,.9),(.45,.88),(.7,.9),(.9,1)]),(0,[(.43,0),(.45,.25),(.4,.53),(.32,.76),(.24,1)])]}
def buf(m,r):return distance_transform_edt(~m,sampling=25)<=r if m.any() else np.zeros(m.shape,bool)
rows=[]
for src in raw['sources']:
    assert 'path' in src and sha(R/src['path'])==src['sha256'];ident=src['id'];suffix=ident.removeprefix(src['source']+'_')
    with rasterio.open(R/src['path']) as ds:z=ds.read(1);valid=ds.read_masks(1)>0;t=ds.transform
    masks={k:np.zeros(z.shape,bool) for k in ('coverage','dark','bright','manual','prior_frames')};photo=np.full((*z.shape,3),232,np.uint8);images=[];tileframes={}
    for imrow in [r for r in raw['images'] if r['id'].startswith(ident+'_')]:
        assert sha(R/imrow['path'])==imrow['sha256'];west,south,east,north=imrow['bounds_utm'];rr=round((t.f-north)/25);cc=round((west-t.c)/25);h=round((north-south)/25);w=round((east-west)/25);sl=np.s_[rr:rr+h,cc:cc+w];tileframes[imrow['index']]=(rr,cc,h,w)
        with Image.open(R/imrow['path']) as im:rgb=np.asarray(im.convert('RGB'));photo[sl]=np.asarray(im.resize((w,h),Image.Resampling.BOX))
        maximum=rgb.max(axis=2);labs,n=label(maximum<55);sizes=np.bincount(labs.ravel());dark=sizes>=40;dark[0]=False
        masks['dark'][sl]|=dark[labs].reshape(h,5,w,5).any(axis=(1,3));masks['bright'][sl]|=(maximum>=200).reshape(h,5,w,5).any(axis=(1,3));masks['coverage'][sl]=True;images.append(imrow)
    for k,x0,y0,x1,y1,reason in boxes[suffix]:
        rr,cc,h,w=tileframes[k];masks['manual'][rr+int(y0*h):rr+int(np.ceil(y1*h)),cc+int(x0*w):cc+int(np.ceil(x1*w))]=True
    shapes=[]
    for k,points in lines[suffix]:
        rr,cc,h,w=tileframes[k];shapes.append((dict(type='LineString',coordinates=[list(t*(cc+x*w,rr+y*h)) for x,y in points]),1))
    if shapes:masks['manual']|=rasterize(shapes,out_shape=z.shape,transform=t,all_touched=True,dtype='uint8').astype(bool)
    yy,xx=np.indices(z.shape);x=t.c+(xx+.5)*25;y=t.f-(yy+.5)*25
    for prior in approval['registered_frames']:
        if prior['source_id']!=src['source'] or prior['height_key'] is not None:continue
        tt=prior['transform'];hh,ww=prior['shape'];masks['prior_frames']|=(x>=tt[2])&(x<tt[2]+ww*25)&(y<=tt[5])&(y>tt[5]-hh*25)
    for collection in ('standingwater','wetland','roadlink'):
        item=next(r for r in raw['features'] if r['id']==ident and r['collection']==collection);shapes=[]
        if 'path' in item:
            assert sha(R/item['path'])==item['sha256'];shapes=[(transform_geom('EPSG:4326','EPSG:25830',f['geometry']),1) for f in read(R/item['path'])['features'] if f.get('geometry')]
        masks[collection]=rasterize(shapes,out_shape=z.shape,transform=t,all_touched=True,dtype='uint8').astype(bool) if shapes else np.zeros(z.shape,bool)
    cuts=[('prior_50m',buf(masks['prior_frames'],50)),('manual_100m',buf(masks['manual'],100)),('water_150m',buf(masks['standingwater']|masks['wetland'],150)),('road_100m',buf(masks['roadlink'],100)),('invalid_150m',buf(~valid|(z<=0),150)),('dark_75m',buf(masks['dark'],75)),('bright_75m',buf(masks['bright'],75)),('edges_100m',distance_transform_edt(np.pad(masks['coverage'],1),sampling=25)[1:-1,1:-1]<=100)]
    candidate=np.ones(z.shape,bool);removed={}
    for key,cut in cuts:removed[key]=int((candidate&cut).sum())/1600;candidate&=~cut;masks[key]=cut
    labs,n=label(candidate,np.ones((3,3),bool));sizes=np.bincount(labs.ravel());small=sizes<1600;small[0]=False;masks['small']=small[labs];removed['small']=int((candidate&masks['small']).sum())/1600;candidate&=~masks['small']
    masks['candidate']=candidate;masks['observed_safe']=binary_erosion(candidate,np.ones((5,5),bool));p=O/(ident+'.npz');np.savez_compressed(p,**masks,photo=photo)
    rows.append(dict(src,mask_path=str(p.relative_to(R)),mask_sha256=sha(p),images=images,manual_boxes=boxes[suffix],manual_lines=lines[suffix],candidate_km2=int(candidate.sum())/1600,safe_centre_area_km2=int(masks['observed_safe'].sum())/1600,removed_sequential_km2=removed))
result=dict(status='ADDITIONAL_SCREENED_CANDIDATES_NOT_ADMITTED',results=rows,candidate_km2=sum(r['candidate_km2'] for r in rows),safe_centre_area_km2=sum(r['safe_centre_area_km2'] for r in rows),raw_report_sha256=sha(rp),layouts=0,newly_admitted_km2=0,limitations='Same dated imagery/product/partial-road limits; whole-feature holds and ambiguity cuts remain conservative review decisions. Candidate masks are not independently qualified or author confirmed. No arrangement or fit.')
(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k!='results'}))
