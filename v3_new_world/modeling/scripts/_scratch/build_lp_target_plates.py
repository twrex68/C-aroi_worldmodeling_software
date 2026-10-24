"""Read-only review plates. REUSE CHECK: uses accepted source plates and native partition/control inventories."""
from pathlib import Path
import io, json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

root=Path(__file__).resolve().parents[4]
dest=root/'Review/overlays and ai output/LP_target_manifest_20261019'
m=json.loads((dest/'LP_feature_manifest.json').read_text(encoding='utf-8'))
cls=np.load(root/'v3_new_world/modeling/intermediates/rf1/partition_20260924_v17d_lp/lp_partition.npz')['cls']
W,H=1440,900; pdf=canvas.Canvas(str(dest/'LP_feature_locator_plates.pdf'),pagesize=(W,H))
colors=np.array([(73,159,207),(84,181,225),(62,124,183),(73,138,189),(115,110,125),(162,105,72),(167,153,92),(207,183,96),(127,169,108),(204,151,88),(187,98,104),(112,155,101),(112,174,105)],dtype=np.uint8)
font='Helvetica'; bold='Helvetica-Bold'; page_no=0
def txt(x,y,s,size=13,color='#17324D',strong=False):
    pdf.setFillColor(color);pdf.setFont(bold if strong else font,size);pdf.drawString(x,y,str(s)[:180])
def header(code,title,sub):
    global page_no
    page_no+=1;pdf.setFillColorRGB(.963,.974,.98);pdf.rect(0,0,W,H,fill=1,stroke=0)
    pdf.setFillColorRGB(.07,.20,.30);pdf.rect(0,H-92,W,92,fill=1,stroke=0)
    txt(38,H-43,f'{code}  {title}',26,'#FFFFFF',True);txt(40,H-69,sub,12,'#DDE9F0')
    txt(38,45,'Review question: Are the labelled targets on this page correctly identified from their source controls?',10,'#4F6170')
    txt(38,24,f'LP target review | source control, not final terrain | page {page_no}',11,'#4F6170')
def finish():pdf.showPage()
def bounds(y,x,box=None,pad=1.5,minspan=150,maxspan=1800):
    if box:
        y0,x0,y1,x1=box; cy=(y0+y1)/2;cx=(x0+x1)/2;sy=max(minspan,(y1-y0)*pad);sx=max(minspan,(x1-x0)*pad)
    else:cy,cx=y,x;sy=sx=minspan
    sy=min(maxspan,sy);sx=min(maxspan,sx)
    return max(0,int(cy-sy/2)),max(0,int(cx-sx/2)),min(7572,int(cy+sy/2)),min(8192,int(cx+sx/2))
def mapimg(box,w,h,points=(),special=None,line=None):
    y0,x0,y1,x1=box; arr=cls[y0:y1,x0:x1]
    if arr.size==0:return Image.new('RGB',(w,h),'white')
    im=Image.fromarray(colors[arr]).resize((w,h),Image.Resampling.NEAREST)
    dr=ImageDraw.Draw(im)
    for y,x,c,r in points:
        px=int((x-x0)*w/(x1-x0));py=int((y-y0)*h/(y1-y0));dr.ellipse((px-r,py-r,px+r,py+r),outline=c,width=3)
        dr.line((px-8,py,px+8,py),fill=c,width=2);dr.line((px,py-8,px,py+8),fill=c,width=2)
    if special:
        pts=[(int((x-x0)*w/(x1-x0)),int((y-y0)*h/(y1-y0))) for x,y in special]
        if len(pts)>2:dr.polygon(pts,outline='#D81E36',width=3)
    if line:
        pts=[(int((x-x0)*w/(x1-x0)),int((y-y0)*h/(y1-y0))) for x,y in line]
        if len(pts)>1:dr.line(pts,fill='#E1193F',width=5,joint='curve')
    return im
def frame(im,x,y,w,h):
    pdf.drawImage(ImageReader(im),x,y,w,h)
    pdf.setStrokeColorRGB(.55,.63,.68);pdf.rect(x,y,w,h,stroke=1,fill=0)
def card(i,r,x,y,w=326,h=184,extra=None):
    yy,xx=r.get('native_y'),r.get('native_x'); box=bounds(yy,xx,r.get('bbox_yxyx'),pad=2,minspan=100,maxspan=850)
    if r.get('hull_xy'):
        hull=r['hull_xy'];box=bounds(yy,xx,[min(y for x,y in hull),min(x for x,y in hull),max(y for x,y in hull),max(x for x,y in hull)],pad=1.2,minspan=100,maxspan=850)
    if r.get('line_xy'):
        line=r['line_xy']; box=bounds(yy,xx,[min(y for x,y in line),min(x for x,y in line),max(y for x,y in line),max(x for x,y in line)],pad=1.5,minspan=20,maxspan=1400)
    im=mapimg(box,w-16,h-55,[(yy,xx,'#E1193F',8)],special=r.get('hull_xy'),line=r.get('line_xy'))
    dr=ImageDraw.Draw(im)
    dr.text((6,im.height-31),f"{r['lat']:.2f} N, {r['lon']:.2f} E",fill='white',stroke_fill='#17324D',stroke_width=2)
    dr.text((6,im.height-17),f"{box[2]-box[0]} x {box[3]-box[1]} native px",fill='white',stroke_fill='#17324D',stroke_width=2)
    frame(im,x+8,y+8,w-16,h-55)
    txt(x+8,y+h-20,r['id'],12,'#17324D',True)
    t=extra(r) if extra else f"native {int(yy)}, {int(xx)} | {box[2]-box[0]} x {box[3]-box[1]} px view"
    txt(x+8,y+h-39,t,9,'#4D6070')
def cards(code,title,sub,rows,extra=None):
    for start in range(0,len(rows),16):
        header(f'{code}-{start//16+1:02d}',title,sub)
        for j,r in enumerate(rows[start:start+16]):
            col=j%4; rr=j//4; card(j,r,38+col*349,625-rr*185,extra=extra)
        finish()
def source_plate(code,title,sub,path):
    header(code,title,sub)
    im=Image.open(path).convert('RGB'); iw,ih=im.size; scale=min(1350/iw,740/ih)
    dw,dh=iw*scale,ih*scale; frame(im,(W-dw)/2,70+(745-dh)/2,dw,dh)
    finish()
def source_crop_plate(code,title,sub,path,box):
    header(code,title,sub)
    im=Image.open(path).convert('RGB').crop(box);iw,ih=im.size;scale=min(1350/iw,735/ih)
    dw,dh=iw*scale,ih*scale;frame(im,(W-dw)/2,70+(740-dh)/2,dw,dh)
    finish()

header('00','LP feature target locator packet','Workbook IDs correspond to page codes; one labelled target per enlarged card')
lines=[('Scope','Read-only target binding for full-sheet LP review.'),('Cell frame','Native LP: 7,572 rows x 8,192 columns. Cell count is source grid, not 1 km proof.'),('Range/pass','Ruled range types; seven author passes and eleven derived corridors are distinct.'),('Lones','252 connected components; derived review IDs, not author stamp IDs.'),('Islands','264 LP inventory islands; every island gets one zoom card.'),('Fjords','Current R145c control: 1,239 trunks + 117,341 branches. Full IDs are in workbook.'),('Carrand','Four approved lake beds and approved five-falls geography; fit remains open.'),('Seas','Accepted Libera/Kunis source outlines; final GIS polygons wait for final shore.'),('No acceptance claim','These plates do not certify full-sheet physical terrain or GIS geometry.')]
for j,(a,b) in enumerate(lines):txt(68,730-j*63,a,17,'#17324D',True);txt(340,730-j*63,b,16,'#344D5B')
for j,(label,col) in enumerate([('water',colors[0]),('range',colors[4]),('lone',colors[5]),('pass',colors[7]),('rift',colors[10]),('plain',colors[12])]):
    x=70+j*210;pdf.setFillColorRGB(*(float(v)/255 for v in col));pdf.rect(x,115,22,16,fill=1,stroke=0);txt(x+30,117,label,12)
finish()
header('LOC-01','Full LP context','Source partition background; markers are linked to detailed pages and workbook rows')
overview=mapimg((0,0,7572,8192),970,715)
dr=ImageDraw.Draw(overview)
for j,r in enumerate(m['tabs']['Ranges']):
    x=int(r['native_x']*970/8192);y=int(r['native_y']*715/7572)
    dr.ellipse((x-6,y-6,x+6,y+6),fill='#E32636',outline='white',width=2)
    dr.text((x+7,y-12),str(j+1),fill='white',stroke_width=2,stroke_fill='#17324D')
frame(overview,40,78,970,715)
txt(1040,760,'Map key',17,'#17324D',True)
for j,r in enumerate(m['tabs']['Ranges']):txt(1040,730-j*43,f"{j+1}  {r['id']}  {r['family'].split(' ')[0]}",11)
txt(1040,180,'Labels continue at larger zoom.',12,'#4D6070')
finish()
cards('RG','Mountain ranges','Each panel is centred on one ruled range; red cross is the atlas centroid',m['tabs']['Ranges'],lambda r:f"{r['family'][:24]} | crest p99 {r['crest_p99_m']} m")
header('MF-01','Required mountain terrain facets','Targets apply to each requested family; local front/deep/hinterland boundaries remain to be derived and reviewed')
mf=m['tabs']['Mountain facets']
for j,family in enumerate(['Andean','Himalayan','Alpine','Lone']):
    x=42+j*350;pdf.setFillColorRGB(.91,.94,.96);pdf.roundRect(x,170,326,585,10,fill=1,stroke=0)
    txt(x+18,710,family,22,'#17324D',True)
    part=[r for r in mf if r['family']==family]
    for k,r in enumerate(part):
        txt(x+18,650-k*112,r['facet'],16,'#17324D',True)
        txt(x+18,625-k*112,r['candidate_source'][:42],10,'#4D6070')
        txt(x+18,607-k*112,'window + physical proof pending',10,'#A25A3F')
finish()
cards('PA','Author-marked passes','Red outline is the author footprint; physical traversability remains to be proven',m['tabs']['Author passes'],lambda r:f"{r['associated_range']} | native {int(r['native_y'])}, {int(r['native_x'])}")
cards('CO','Derived corridor IDs','Historical derived throats, separate from the seven author-marked pass footprints',m['tabs']['Derived corridors'])
cards('LN','Lone mountain components','One source component per panel; derived IDs do not identify individual author stamps',m['tabs']['Lone components'],lambda r:f"{r['pixels']:,} native cells | {r['lat']:.2f} N, {r['lon']:.2f} E")
cards('RR','Rough terrain regions','Panel centre is area-weighted from province centroids; consult the workbook for all members',m['tabs']['Rough regions'],lambda r:r['kind'][:39])
cards('PL','Plains review sites','C coastal, M mountain-adjacent, I isolated; accepted locations for terrain review',m['tabs']['Plains'],lambda r:r['kind'])
cards('RF','Riftlands','Source partition and target bbox; native class is not a final physical terrain result',m['tabs']['Riftlands'])
cards('BA','Drainage basin sinks','Historical v1 routing ledger; reconcile R130 before producer use',m['tabs']['Basins'],lambda r:f"{r['continent']} | {r['status']} | {r['terminal_kind']}")
cards('IS','LP islands','Every inventory island gets a zoom panel; small source islands remain pixel-limited',m['tabs']['Islands'],lambda r:f"{str(r['name'] or 'Unnamed')[:19]} | {r['area_km2']:.0f} km2 | {str(r['group'] or '')[:13]}")
base=root/'Review/overlays and ai output/LP_suitability_review_20261018'
source_plate('SE-01','Libera Sea accepted source footprint','P1c accepted source-map interpretation; final polygon held for native final shore',base/'P1c_libera_boundary_candidate_plate.png')
source_plate('SE-02','Kunis Sea accepted source footprint','P1e yellow-mark interpretation accepted; final polygon held for native final shore',base/'P1e_kunis_boundary_candidate_plate.png')
lake_plate=root/'ChatGPT/world_model/evidence/carrand_named_lake_beds_review_v2.work/CARRAND_NAMED_LAKE_BEDS_REVIEW_v2.png'
source_plate('CA-01','Carrand four-lake bed review','Approved bed review source; this sheet does not certify surrounding terrain fit',lake_plate)
for code,name,box in [('CA-CARRAND','Carrand Sea',(0,500,1400,1510)),('CA-WURAN','Wuran Lake',(1400,500,2800,1510)),('CA-OSUL','Osul Lake',(0,1460,1400,2500)),('CA-SARAL','Lake Saral',(1400,1460,2800,2500))]:
    source_crop_plate(code,name+' approved bed','Enlarged crop of the same approved four-lake review source',lake_plate,box)
source_plate('CA-02','Carrand Falls geography','Approved five-falls geography: two isolated, then three close; numerical design pending',root/'ChatGPT/world_model/evidence/carrand_outlet_corrected_v3.work/CARRAND_OUTLET_CORRECTED_v1.png')

# Draw the complete current control once at overview scale; local trunk panels show geometry without crowding IDs.
fjord_path=Path(os.environ.get('LP_FJORD_CONTROL_READ_COPY',root/'Review/overlays and ai output/S13_compositions/control_LPF-b1_full.json'))
fjord=json.load(open(fjord_path,encoding='utf-8'))['features']
header('FJ-OV','Current LP fjord control','All 118,580 control centrelines drawn; individual IDs and parents are searchable in the two fjord tabs')
im=mapimg((0,0,7572,8192),1080,725);dr=ImageDraw.Draw(im);n=0
for f in fjord:
    pts=[(int(p['x']*1080/8192),int(p['y']*725/7572)) for p in f['centreline_native']]
    if len(pts)>1:dr.line(pts,fill='#13375E' if f['kind']=='trunk_valley' else '#3968A1',width=2 if f['kind']=='trunk_valley' else 1)
    n+=1
frame(im,40,76,1080,725);txt(1140,756,f'Drawn: {n:,}',16,'#17324D',True)
txt(1140,718,'1,239 trunks',13);txt(1140,690,'117,341 branches',13)
txt(1140,635,'Source control only.',13);txt(1140,608,'Carve and shore pending.',13)
finish()
trunks=sorted(m['tabs']['Fjord trunks'],key=lambda r:r['native_x']); sample=[trunks[int((len(trunks)-1)*q)].copy() for q in (.1,.37,.63,.9)]
branches=sorted(m['tabs']['Fjord branches'],key=lambda r:r['native_x']); bs=[branches[int((len(branches)-1)*q)].copy() for q in (.1,.37,.63,.9)]
selected={r['id'] for r in sample+bs}
for f in fjord:
    if f['id'] in selected:
        r=next(v for v in sample+bs if v['id']==f['id']);r['line_xy']=[(p['x'],p['y']) for p in f['centreline_native']]
cards('FJ-DET','Fjord trunk detail locators','Red line is the actual current control centreline, with ID outside the map',sample,lambda r:f"{r['length_km']} km | {r['tier']} | native {int(r['native_y'])}, {int(r['native_x'])}")
cards('FB-DET','Fjord branch detail locators','Red line is the actual current control centreline; parent and tier are in workbook',bs,lambda r:f"{r['tier']} | parent {str(r['parent_id'])[:18]}")
pdf.save();print('pages',page_no,'fjord centrelines',n)
