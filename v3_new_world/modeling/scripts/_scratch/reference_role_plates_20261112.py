"""Two R117 layouts: Spanish role candidates and dated Southland context.
REUSE CHECK: verified packages, direct registered imagery and house rendering.
No photographic synthesis, new masks, terrain edits or source admission.
"""
from pathlib import Path
import argparse,hashlib,json,sys,traceback
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import binary_erosion
import cearoi_render_v2 as RD
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
rp=B/'rr12/out/REPORT.json';report=read(rp);vp=B/'rv12r2/out/REPORT.json';verify=read(vp);assert verify['passed'] and verify['producer_report_sha256']==sha(rp)
direct=read(B/'rd12/out/REPORT.json');assert direct['passed']
font=ImageFont.truetype('arial.ttf',23);small=ImageFont.truetype('arial.ttf',21);title=ImageFont.truetype('arial.ttf',34)
plates=[]
def page_new(height):
    page=Image.new('RGB',(2400,height),'white');return page,ImageDraw.Draw(page)
def text(x,y,s,f=font):
    assert x+d.textlength(s,font=f)<2380,(x,s)
    d.text((x,y),s,font=f,fill=(20,25,30))
def wrap(x,y,s,width=285):
    line=''
    for word in s.split():
        v=(line+' '+word).strip()
        if d.textlength(v,font=small)>width:text(x,y,line,small);y+=27;line=word
        else:line=v
    if line:text(x,y,line,small);y+=27
    return y+12
def save(page,name,kind,inputs):
    p=O/name;page.save(p);plates.append(dict(path=p.relative_to(R).as_posix(),sha256=sha(p),kind=kind,dimensions=list(page.size),inputs=inputs))
    (O/'REPORT.json').write_text(json.dumps(dict(plates=plates,layouts=len(plates),new_admission_km2=0),indent=2)+'\n',encoding='utf-8')
page,d=page_new(2480)
text(30,22,'Spanish landscapes | provisional roles and quality holds',title)
text(30,72,'Gold = rolling candidate; blue = lowland/valley context; purple = unresolved structural terrain; green = mixed south.')
text(30,112,'Pale grey = quality hold; dark grey = missing source. Role boundaries are approximate. No new sample is admitted.')
colors={1:(220,175,65),2:(85,155,215),3:(175,125,205),4:(110,175,130)}
for index,r in enumerate(report['sources']):
    assert sha(R/r['package']['path'])==r['package']['sha256']
    with np.load(R/r['package']['path']) as f:a={k:f[k] for k in f.files}
    base=170+index*1090;label='Cordoba' if r['id'].endswith('cordoba') else 'Guadalete / Jerez'
    text(30,base,label+' | observed 1,402 km2 | candidate after holds '+f"{r['candidate_landscape_km2']:,.3f} km2",title)
    text(30,base+48,'Same acquired footprint: original centre plus the full retained southern strip. No elevation resampling.')
    text(30,base+87,'DTM + provisional terrain roles');text(1060,base+87,'PNOA2013' if index==0 else 'PNOA2016')
    z=np.where(a['valid'],a['height_m'],0);relief=RD.render(z,.025,exag=2,shade_transfer=(0.,1.));photo=a['photo'].copy()
    for code,color in colors.items():m=a['role']==code;relief[m]=(relief[m]*.65+np.array(color)*.35).astype('uint8')
    for pic in (relief,photo):
        pic[a['quality_hold']]=(pic[a['quality_hold']]*.20+np.array([225,225,225])*.80).astype('uint8')
        pic[~a['valid']]=[135,135,135]
    edge=a['valid']&~binary_erosion(a['valid'],np.ones((3,3),bool));relief[edge]=[135,135,135]
    for x,pic in zip((30,1060),(relief,photo)):
        page.paste(Image.fromarray(pic).resize((980,784),Image.Resampling.LANCZOS),(x,base+125));d.rectangle((x,base+125,x+980,base+909),outline='black',width=2)
        d.line((x,base+935,x+196,base+935),fill='black',width=5);text(x+210,base+919,'10 km')
    y=base+125
    notes=[f"Rolling candidate: {r['role_stats']['1']['candidate_km2']:,.3f} km2",f"Held: {r['quality_hold_km2']:,.3f} km2",
        'Neighboring terrain remains context, not A1.', 'Cultivation is recorded; no pristine erosion-rate inference.',
        'Water: 150 m hold; known roads and manual works: 100 m hold. These are conservative review buffers.',
        'Road catalogue incomplete. Minor works can remain.', 'LiDAR DTM: 25 m cells, integer-metre heights. Local accuracy unmeasured.',
        'North up, EPSG:25830. Light 315/45, x2; fixed 0-1 shade transfer.',
        'Above 1,000 km2 size screen; qualification remains open.' if index==0 else '87.435625 km2 below sample minimum; not counted.']
    for note in notes:y=wrap(2080,y,note)
    assert y<base+1000
    text(30,base+975,'Role package SHA-256: '+r['package']['sha256'],small)
    text(30,base+1010,'No new source identity: these are the same retained Spanish examples. Parent region: Andalusian sedimentary campinas.',small)
text(30,2360,'Interpretation evidence: observed DTM/PNOA context, IAPH regional landscape descriptions and positive IGN feature records.',small)
text(30,2400,'Source credits: IGN/CNIG MDT25-cob1 and PNOA imagery, CC BY 4.0 scne.es. Exact historical fitting masks remain unchanged.',small)
save(page,'review_spanish_roles.png','provisional role and quality review',[r['package'] for r in report['sources']])
page,d=page_new(2390);src=read(B/'lc12/out/REPORT.json')['sources'][0]
with np.load(R/src['path']) as f:z=f['height_m'];oldmask=f['historical_fit_mask']
with np.load(R/direct['package']['path']) as f:photo=f['photo'];coverage=f['image_coverage']
assert coverage.all();relief=RD.render(z,.025,exag=2,shade_transfer=(0.,1.))
edge=oldmask&~binary_erosion(oldmask,iterations=3)
text(30,22,'Southland | dated 2023 aerial context closes the imagery-age gap',title)
text(30,72,'2,500 km2 observed DTM and dated imagery. This mixed landscape still needs terrain-role and works qualification.')
text(30,112,'Cyan = historical 180 km2 fitting patch. Hokonui hills, surrounding lowlands and the rolling apron remain distinct.')
text(30,170,'DTM, unchanged 25 m grid');text(1060,170,'Council rural aerial mosaic | January-April 2023')
for x,pic in zip((30,1060),(relief,photo)):
    pic=pic.copy();pic[edge]=[0,220,235];page.paste(Image.fromarray(pic).resize((980,980),Image.Resampling.LANCZOS),(x,215))
    d.rectangle((x,215,x+980,1195),outline='black',width=2);d.rectangle((x+490,215+490,x+686,215+686),outline=(225,145,0),width=3)
    d.line((x,1220,x+196,1220),fill='black',width=5);text(x+210,1204,'10 km')
text(30,1290,'Matched 10 km detail | orange locator above');text(1060,1290,'Forest, pasture and worked-ground context')
for x,pic in zip((30,1060),(relief,photo)):
    page.paste(Image.fromarray(pic[1000:1400,1000:1400]).resize((800,800),Image.Resampling.NEAREST),(x,1335))
    d.rectangle((x,1335,x+800,2135),outline='black',width=2);d.line((x,2160,x+160,2160),fill='black',width=5);text(x+172,2144,'2 km')
y=215
for note in ['345 intersecting native footprints; capture dates 19 Jan to 30 Apr 2023.',
    'Native aerial product: 0.25 m. Requested mosaic: 13.1875 m. Registered view: 25 m.',
    'All 4,000,000 registered image pixels checked against direct native-pixel lookup.',
    'Dated footprint coverage and image coverage both span the full source frame.',
    'A blank custom-CRS export is retained as rejected. Native EPSG:2193 export succeeded.',
    'Source-frame north up. DTM light 315/45, x2, fixed transfer 0-1.',
    'Current imagery shows forest, managed pasture and works. Their roles still need exact review.']:
    y=wrap(2080,y,note)
y=1335
for note in ['The old WELD 2000 image remains historical evidence.',
    'The DTM remains the separately pinned council LiDAR delivery, NZVD2016.',
    'Improved image dates do not establish local height accuracy or qualified A1 area.',
    'No source centre moved; no terrain heights changed; no new bank admission.']:
    y=wrap(2080,y,note)
text(30,2230,'Direct image package SHA-256: '+direct['package']['sha256'],small)
text(30,2270,'Credits: Environment Southland rural imagery and LiDAR; LINZ lineage. Public service metadata and footprint dates retained.',small)
text(30,2310,'Evidence: REFERENCE_ROLE_QUALIFICATION_2026-11-12.md. Study context is not a copy/paste template for generated Cearoi terrain.',small)
save(page,'review_southland_2023.png','dated source imagery and morphology context',[direct['package'],direct['source_package']])
