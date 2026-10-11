"""Render actual paired confluence geometry and diagnose the clipped B3 crop."""
from pathlib import Path
import numpy as np
from scipy.ndimage import label,binary_erosion
from PIL import Image,ImageDraw,ImageFont
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import saral_width_revision_reader_v1 as reader
import saral_confluence_reader_v2 as confluence
import saral_bank_preview_v2 as banks
import saral_continuous_terrain_v2 as original
import inventory_carrand_v4 as inv
PROFILE=PKG/'profiles/saral_confluence_review_v2.json'
BG='#f8f5eb';INK='#28454a';BLUE='#16879d';GRID='#d8dad1';BROWN='#9c6749'


def font(n,bold=False):return ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if bold else 'arial.ttf'),n)


def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    c=load_json(ROOT/p['inputs']['study']['path']);bv=load_json(ROOT/p['inputs']['broad_verification']['path']);assert c['passed'] and bv['passed']
    main=reader.SaralWidthRevision(ROOT/c['inputs']['main']['path']);tc=load_json(ROOT/c['inputs']['tributaries']['path']);row=tc['payload'];assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    with np.load(ROOT/row['path'],allow_pickle=False) as f:data={k:f[k] for k in f.files}
    branches={r['id']:r for r in tc['branches']};stats={r['id']:r for r in c['junctions']}
    def make(ident):
        row=branches[ident];prefix=row['payload_prefix']+'_';a={k[len(prefix):]:v for k,v in data.items() if k.startswith(prefix)};b=confluence.SaralBranchTerrain(a,main);return b,confluence.SaralConfluence(main,b)
    def patch(b,t,half=7,step=.05):
        axis=np.arange(-half,half+step/2,step);x,y=np.meshgrid(axis,axis);centre=main.xyz(*b.data['native_yx'][-1]);lon=np.arctan2(centre[1],centre[0]);east=np.array([-np.sin(lon),np.cos(lon),0.]);north=np.cross(centre,east);rho=np.hypot(x,y)
        direction=np.divide(x[...,None]*east+y[...,None]*north,rho[...,None],out=np.zeros((*rho.shape,3)),where=rho[...,None]>0);xyz=(np.cos(rho/main.radius)[...,None]*centre+np.sin(rho/main.radius)[...,None]*direction).reshape(-1,3);parts=[]
        for start in range(0,len(xyz),8192):parts.append(t.sample_xyz(xyz[start:start+8192]))
        out={k:np.concatenate([r[k] for r in parts]).reshape(x.shape) for k in parts[0]};return out,axis
    b,t=make('saral.8');small,axis=patch(b,t);large,_=patch(b,t,14,.1);ls,ns=label(small['wet'],np.ones((3,3),bool));ll,nl=label(large['wet'],np.ones((3,3),bool));boundary=set(np.unique(np.r_[ls[0],ls[-1],ls[:,0],ls[:,-1]]));extras=set(np.unique(ls))-set([0,ls[len(axis)//2,len(axis)//2]])
    crop=dict(id='saral.8',small_width_km=14,small_spacing_m=50,small_components=int(ns),extra_components_touch_crop_boundary=bool(extras.issubset(boundary)),expanded_width_km=28,expanded_spacing_m=100,expanded_components=int(nl),all_expanded_wet_cells_connected=bool(nl==1),scope='The small detached map fragment touches the crop boundary; expanded crop checks whether it reconnects outside the original panel. No geometry changed.')
    checks={'B3_crop_fragment_reconnects_in_larger_window':bool(extras.issubset(boundary) and nl==1),'source_study_and_broad_depth_checks_pass':True}
    im=Image.new('RGB',(2800,2250),BG);d=ImageDraw.Draw(im)
    def text(x,y,s,n=27,bold=False,fill=INK):d.text((x,y),s,font=font(n,bold),fill=fill)
    text(60,38,'SARAL TRIBUTARY MOUTHS | joined-bed proposal',49,True)
    text(60,112,'Eleven primary mouths retied to the revised main river | Three physical examples at the same map and profile scales',28)
    text(60,175,'Main river: 1.6-6 km wide. Broad reaches: 10-15 m average depth, deepest points 35-40 m.',30,True)
    text(60,231,'Tributary courses, widths and upstream sections are retained. Colours show depth below the local reference water surface.',26)
    labels=['A | APPROACH TO THE NARROW CANYON','B | CURVED MAIN-RIVER JUNCTION','C | SHALLOW BROAD REACH']
    plate_rows=[]
    for k,ident in enumerate(p['examples']):
        xx=60+915*k;rec=stats[ident];b,t=make(ident);out,axis=patch(b,t);wet=out['wet'];depth=out['depth_m'];scale=np.clip(np.nan_to_num(depth)/90,0,1);light=np.array([178,221,226]);dark=np.array([28,71,106]);rgb=(light[None,None,:]*(1-scale[...,None])+dark[None,None,:]*scale[...,None]).astype(np.uint8);rgb[~wet]=[226,218,194]
        edge=wet&~binary_erosion(wet);rgb[edge]=[51,105,112]
        for value in [10,20,40,60,80]:
            above=wet&(np.nan_to_num(depth)>=value);boundary=above&~binary_erosion(above);rgb[boundary]=np.maximum(rgb[boundary].astype(int)-22,0).astype(np.uint8)
        text(xx,304,labels[k],24,True);text(xx,352,f"{rec['parent_chainage_km']:.0f} km from Saral | {ident}",26)
        x0=xx+30;y0=410;size=790;im.paste(Image.fromarray(rgb[::-1]).resize((size,size),Image.Resampling.NEAREST),(x0,y0));d.rectangle((x0,y0,x0+size,y0+size),outline=INK,width=2)
        for v in [-5,0,5]:
            px=x0+(v+7)/14*size;py=y0+(7-v)/14*size;d.line((px,y0+size,px,y0+size+7),fill=INK,width=2);d.text((px,y0+size+13),str(v),font=font(21),fill=INK,anchor='mt');d.text((x0-9,py),str(v),font=font(21),fill=INK,anchor='rm')
        mx=x0+size-42;my=y0+40;d.rectangle((mx-23,my-24,mx+23,my+80),fill=BG);text(mx-9,my-21,'N',23,True);d.line((mx,my+60,mx,my+12),fill=INK,width=3);d.polygon([(mx,my+7),(mx-8,my+23),(mx+8,my+23)],fill=INK)
        bx=x0+30;by=y0+size-32;bl=2/14*size;d.rectangle((bx-10,by-37,bx+bl+14,by+12),fill=BG);d.line((bx,by,bx+bl,by),fill=INK,width=4);text(bx,by-31,'2 km',22)
        text(xx+100,1250,'East / north distance from the junction (km)',23)
        text(xx,1303,f"Main {rec['main_width_km']:.2f} km | tributary {rec['tributary_mouth_width_km']:.2f} km",27,True)
        text(xx,1344,f"Main centre depth {rec['main_centre_depth_m']:.1f} m",26)
        # Longitudinal actual merged bed, compared with the endpoint-only retie.
        s=b.data['chainage_km'];ss=np.linspace(s[-1]-7,s[-1],1001);ids=np.clip(np.searchsorted(s,ss,side='right')-1,0,len(s)-2);f=(ss-s[ids])/(s[ids+1]-s[ids]);theta=f*b.theta[ids];pts=np.cos(theta)[:,None]*b.a[ids]+np.sin(theta)[:,None]*b.tangent[ids];new=t.sample_xyz(pts);raw=b.sample_xyz(pts);datum=float(main.data['water_m'][branches[ident]['parent_vertex']])
        xl=xx+74;xr=xx+820;yt=1450;yb=1735
        def xp(distance):return xl+(7-distance)/7*(xr-xl)
        def yp(h):return yt+(10-h)/120*(yb-yt)
        for z in [0,-25,-50,-75,-100]:
            yy=yp(z);d.line((xl,yy,xr,yy),fill=GRID,width=1);d.text((xl-10,yy),str(z),font=font(20),fill=INK,anchor='rm')
        dist=s[-1]-ss
        for values,color,width in [(raw['bed_m']-datum,'#a6a6a0',3),(new['bed_m']-datum,BROWN,4),(new['water_m']-datum,BLUE,3)]:d.line([(xp(v),yp(h)) for v,h in zip(dist,values)],fill=color,width=width)
        for v in [7,5,3,1,0]:d.text((xp(v),yb+12),str(v),font=font(21),fill=INK,anchor='mt')
        d.rectangle((xl,yt,xr,yb),outline=INK,width=2);text(xx+80,yb+51,'Kilometres along tributary to main centre',23)
        ve=((yb-yt)/120)/((xr-xl)/7000);text(xx+80,yb+91,f'Height relative to junction water (m) | {ve:.1f}x vertical',21)
        plate_rows.append(dict(id=ident,profile_maximum_bed_raise_m=float(np.max(new['bed_m']-raw['bed_m']))))
    text(60,1880,'Depth colours',26,True)
    for k,z in enumerate([0,10,20,40,60,90]):
        v=z/90;col=tuple((np.array([178,221,226])*(1-v)+np.array([28,71,106])*v).astype(int));x=280+k*170;d.rectangle((x,1882,x+45,1912),fill=col);text(x+57,1880,f'{z} m',23)
    text(1580,1880,'Profiles: blue = reference water',25);text(1580,1923,'brown = joined bed; grey = endpoint-only retie',25)
    text(60,1980,'The joined bed follows the lower incoming bed, removing the shoulders produced by averaging two different sections.',27,True)
    text(60,2030,'All eleven junction centres and exclusive channel regions are preserved in the measured patches; no dry sill was introduced.',25)
    text(60,2073,'Broad-patch averages remain within 10-15 m after these joins. Land colour shows footprint context, not completed banks.',25)
    text(60,2116,'Reference water remains illustrative: five joins have small local reversals. Final banks, flow speeds and hydraulic feasibility are pending.',24)
    text(60,2180,'REVIEW: joined-bed forms at the eleven primary mouths. Widths, broad-depth limits and upstream tributaries remain accepted.',26,True)
    dest=report.parent/'SARAL_CONFLUENCE_REVIEW_v2.png';im.save(dest);out=report.parent/'SARAL_CONFLUENCE_REVIEW_v2.json'
    record=dict(schema='saral-confluence-review-v2',inputs=p['inputs'],plate=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),examples=p['examples'],profiles=plate_rows,crop_diagnostic=crop,checks=checks,question='Accept the joined-bed forms at the eleven primary tributary mouths, represented by these narrow, curved and broad-reach examples?',review_scope='Submerged junction geometry only. Reference water is illustrative; banks, full-network continuity and hydraulics remain pending.',approved=False,terrain_adopted=False,hydrology_computed=False)
    write_new_json(out,record);write_new_json(report,dict(passed=all(checks.values()),checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),plate=record['plate'],crop_diagnostic=crop))


if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [reader,confluence,banks,original,inv]]))
