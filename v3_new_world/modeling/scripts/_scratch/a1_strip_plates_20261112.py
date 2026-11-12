"""Two exact-mask author plates with full registered 50 km source context.
Reuse house relief, matched aerial detail and prior acceptance display. All
resizing is display-only; masks and source heights stay in separate 25 m frames.
"""
from pathlib import Path
import argparse,hashlib,json,textwrap
import numpy as np
import rasterio
from rasterio.transform import Affine
from rasterio.warp import reproject,Resampling
from pyproj import Transformer
from scipy.ndimage import binary_erosion,label,center_of_mass
from PIL import Image,ImageDraw,ImageFont
import cearoi_render_v2 as RD
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
report=read(B/'a1_strip_masks_final_20261112/out/REPORT.json');verification=read(B/'a1_strip_verify_20261112/out/REPORT.json');assert verification['passed']
current=read(B/'spain_confirmation_20261111/out/APPROVAL.json');base=read(B/'qualification_confirmation_20261110/APPROVAL.json')
refs=read(B/'qualification_screen_20261110/out/READBACK.json')['references'];plates=[]
font=ImageFont.truetype('arial.ttf',23);small=ImageFont.truetype('arial.ttf',20);title=ImageFont.truetype('arial.ttf',34)
def save():
    (O/'REPORT.json').write_text(json.dumps(dict(plates=plates,layouts=len(plates),newly_admitted_km2=0,mask_report_sha256=sha(B/'a1_strip_masks_final_20261112/out/REPORT.json')),indent=2)+'\n',encoding='utf-8')
for name in ['campina_cordoba','campina_guadalete']:
    source_rows=[r for r in report['results'] if r['source']==name];prior=next(r for r in current['additions'] if r['source_id']==name)
    with rasterio.open(R/prior['grid_path']) as ds:z0=ds.read(1);t0=ds.transform
    t=Affine(25,0,t0.c-10000,0,-25,t0.f+10000);shape=(2000,2000)
    z=np.zeros(shape,np.float32);valid=np.zeros(shape,bool);photo=np.full((*shape,3),232,np.uint8);coverage=np.zeros(shape,bool);proposed=np.zeros(shape,bool);accepted=np.zeros(shape,bool)
    z[400:1600,400:1600]=z0;valid[400:1600,400:1600]=True
    with np.load(B/'spain_review_screen_20261111/out'/f'{name}.npz') as f:photo[400:1600,400:1600]=f['photo'];coverage[400:1600,400:1600]=f['coverage']
    with np.load(R/prior['mask_path']) as f:accepted[400:1600,400:1600]=f[prior['mask_key']]
    ref=next(r for r in refs if r['id']==name)
    with np.load(base['mask_path']) as f:anchor=f[name+'_proposed']
    display_anchor=np.zeros(shape,np.uint8)
    reproject(anchor.astype('uint8'),display_anchor,src_transform=Affine(*ref['transform'][:6]),src_crs=ref['crs_wkt'],dst_transform=t,dst_crs='EPSG:25830',resampling=Resampling.nearest)
    accepted|=display_anchor.astype(bool)
    for row in source_rows:
        assert sha(R/row['masks'])==row['masks_sha256'] and sha(R/row['grid_path'])==row['grid_sha256']
        with rasterio.open(R/row['grid_path']) as ds:zz=ds.read(1);vv=ds.read_masks(1)>0;tt=ds.transform
        rr=round((t.f-tt.f)/25);cc=round((tt.c-t.c)/25);dest=(slice(rr,rr+zz.shape[0]),slice(cc,cc+zz.shape[1]))
        overlap=valid[dest]&vv;assert np.array_equal(z[dest][overlap],zz[overlap])
        z[dest]=zz;valid[dest]=vv
        with np.load(R/row['cache']) as f:photo[dest]=f['photo'];coverage[dest]=f['coverage']
        with np.load(R/row['masks']) as f:mm=f['proposed_addition'];assert not (proposed[dest]&mm).any();proposed[dest]|=mm
    area=int(proposed.sum())/1600;assert area==sum(r['proposed_addition_km2'] for r in source_rows) and not (proposed&accepted).any()
    raw_relief=RD.render(z,.025,exag=2,shade_transfer=(0.,1.));raw_relief[~binary_erosion(valid)]=232;photo[~coverage]=232
    groups,n=label(proposed,np.ones((3,3),bool));sizes=np.bincount(groups.ravel());sizes[0]=0;cy,cx=center_of_mass(proposed,groups,int(sizes.argmax()))
    top=int(np.clip(round(cy)-200,0,1600));left=int(np.clip(round(cx)-200,0,1600));sl=(slice(top,top+400),slice(left,left+400))
    def overlay(raw,mask,approved,edge_width):
        pic=raw.astype(float).copy();held=~(mask|approved);pic[held]=.42*pic[held]+.58*220
        pic[mask]=.82*pic[mask]+.18*np.array([225,0,155]);pic[approved]=.84*pic[approved]+.16*np.array([0,205,220])
        pic[mask&~binary_erosion(mask,iterations=edge_width)]=[225,0,155];pic[approved&~binary_erosion(approved,iterations=edge_width)]=[0,170,190]
        return np.clip(pic,0,255).astype('uint8')
    page=Image.new('RGB',(2140,2350),'white');d=ImageDraw.Draw(page)
    def text(x,y,s,f=font):
        box=d.textbbox((x,y),s,font=f);assert box[2]<2130 and box[3]<2340,(s,box);d.text((x,y),s,font=f,fill='black')
    label_name='Cordoba' if 'cordoba' in name else 'Guadalete'
    text(30,18,f'Spanish exclusion mask | {label_name} | +{area:.6f} km2',title)
    text(30,66,'Question: confirm this exact additional source mask, with the recorded limitations?')
    text(30,104,'Magenta: proposed addition. Cyan: previously confirmed. Pale grey: held. North up; height data unchanged.')
    text(30,145,'50 x 50 km context | 25 m DTM, light 315/45, relief x2')
    text(970,145,('PNOA2013' if 'cordoba' in name else 'PNOA2016')+' imagery | 5 m requested sampling')
    for x,raw in [(30,raw_relief),(970,photo)]:
        pic=overlay(raw,proposed,accepted,3);im=Image.fromarray(pic).resize((880,880),Image.Resampling.LANCZOS);page.paste(im,(x,185));d.rectangle((x,185,x+880,1065),outline='black',width=2)
        d.rectangle((x+left*.44,185+top*.44,x+(left+400)*.44,185+(top+400)*.44),outline='#f08000',width=3)
        d.line((x,1090,x+176,1090),fill='black',width=4);text(x+190,1074,'10 km')
    text(30,1140,'Matched 10 x 10 km detail | orange locator above')
    text(970,1140,'Same extent, north-up orientation and physical scale')
    for x,raw in [(30,raw_relief),(970,photo)]:
        im=Image.fromarray(overlay(raw[sl],proposed[sl],accepted[sl],1)).resize((880,880),Image.Resampling.NEAREST);page.paste(im,(x,1180));d.rectangle((x,1180,x+880,2060),outline='black',width=2)
        d.line((x,2080,x+176,2080),fill='black',width=4);text(x+190,2064,'2 km')
    lon,lat=Transformer.from_crs('EPSG:25830','EPSG:4326',always_xy=True).transform(t.c+25000,t.f-25000)
    notes=[f'{lat:.4f} N',f'{abs(lon):.4f} W','EPSG:25830','Context west:',f'{t.c:.1f} m','Context north:',f'{t.f:.1f} m','Detail west:',f'{t.c+left*25:.1f} m','Detail north:',f'{t.f-top*25:.1f} m','Current source:',f'{current["source_areas_km2"][name]:.6f} km2','Proposed addition:',f'{area:.6f} km2','8 examples remain 8.','No admission yet.','Both proposals:',f'+{report["proposed_addition_km2"]:.6f} km2','Conditional total:',f'{report["hypothetical_admitted_km2"]:.6f} km2','Gross surplus:',f'{-report["hypothetical_shortfall_km2"]:.6f} km2','USGS if confirmed:',f'{verification["hypothetical_usgs_percent"]:.4f}%','Selection losses','remain unmeasured.']
    for i,note in enumerate(notes):text(1880,190+i*32,note,small)
    footer=['IGN/CNIG and contributing administrations; first-coverage PNOA LiDAR DTM; dated imagery; CC BY 4.0 scne.es.',
        'Road catalogues are partial; whole-feature, water, works and image-ambiguity cuts are conservative. Minor alterations may remain.',
        'Product-level orthometric lineage retained; local survey epoch and absolute vertical accuracy have not been independently measured.',
        'Separate registered masks preserve prior approvals. Source acceptance does not approve arrangement, fitting or generated terrain.',
        'Proposals close gross area only. A complete single-use arrangement and natural, recognizable-copy-free adaptation still need proof.']
    for i,line in enumerate(footer):text(30,2140+i*39,line,small)
    p=O/f'confirm_{name}.png';page.save(p)
    cache=O/f'{name}_display_masks.npz';np.savez_compressed(cache,proposed=proposed,accepted=accepted,valid=valid,coverage=coverage)
    plates.append(dict(source=name,path=str(p.relative_to(R)),sha256=sha(p),dimensions=list(page.size),proposed_addition_km2=area,
        mask_frames=[dict(id=r['id'],path=r['masks'],sha256=r['masks_sha256'],area_km2=r['proposed_addition_km2']) for r in source_rows],
        context_transform=list(t),detail_window=[top,left,400,400],display_masks=str(cache.relative_to(R)),display_masks_sha256=sha(cache)))
    save();print(label_name,area,flush=True)
