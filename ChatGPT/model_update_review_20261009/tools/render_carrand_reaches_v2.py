"""Render verified Carrand reach data with separate junction labels; no rebuild."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_reaches_v1.json'
BASE=PKG/'evidence/carrand_reaches_v3.work'
def worker(report):
    cfg=load_json(PROFILE); data_path=BASE/'CARRAND_NORTHERN_REACHES_v1.json'
    if file_identity(data_path)['sha256']!='f113ca6dc41399565394d1590b7fffb53bec9d60f1eb6abaef229cbdda03d2ab': raise ValueError('Network identity')
    if not load_json(PKG/'evidence/carrand_reaches_verified_v1.json')['passed']: raise ValueError('Independent network check')
    data=load_json(data_path)
    for k in ('source_view','patch'):
        if file_identity(ROOT/cfg['inputs'][k]['path'])['sha256']!=cfg['inputs'][k]['sha256']: raise ValueError('Input identity')
    if file_identity(ROOT/data['payload']['path'])['sha256']!=data['payload']['sha256']: raise ValueError('Payload identity')
    with np.load(ROOT/cfg['inputs']['source_view']['path'],allow_pickle=False) as a: water=a['water_feature_id']
    with np.load(ROOT/cfg['inputs']['patch']['path'],allow_pickle=False) as a: wet=a['wet_after']
    with np.load(ROOT/data['payload']['path'],allow_pickle=False) as a: owner=a['reach_id']
    out=report.with_name('CARRAND_NORTHERN_REACHES_v2.png')
    render(water,wet,owner,data,out)
    write_new_json(report,{'passed':True,'source_control':file_identity(data_path),'source_payload':data['payload'],'artifacts':{out.name:file_identity(out)},'scope':'Presentation-only label separation; exact verified network unchanged.'})

def render(water,wet,owner,record,path):
    palette=[(88,148,180),(230,157,62),(136,96,177),(36,153,126),(198,100,102),(84,133,81),(122,126,197)]
    rgb=np.full((*water.shape,3),(232,226,211),np.uint8); rgb[wet]=(203,224,235)
    for code in (1,2,3): rgb[water==code]=[(57,131,188),(36,155,127),(126,102,183)][code-1]
    rgb[owner==201]=(57,131,188)
    rgb[owner==202]=(36,155,127)
    rgb[owner==203]=(126,102,183)
    for e in record['reaches']: rgb[owner==e['code']]=palette[(e['code']-1)%len(palette)]
    im=Image.new('RGB',(1770,1250),'white'); panel=Image.fromarray(rgb).resize((1280,980)); im.paste(panel,(35,135)); d=ImageDraw.Draw(im)
    title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',29); f=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',21); sm=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
    d.text((35,25),'Carrand system | separate northern reaches within the approved geography',font=title,fill=(25,45,60))
    d.text((35,72),'Bookkeeping paths and ownership only. Lake levels, internal pools, beds and hydraulic grades remain unresolved.',font=f,fill=(80,90,95))
    oy,ox=record['origin_yx']
    def xy(p): return (35+p[1]-ox,135+p[0]-oy)
    for e in record['reaches']:
        line=[xy(p) for p in e['course_native_yx']]; d.line(line,fill='white',width=4); d.line(line,fill=(35,60,80),width=1)
        p=line[len(line)//2]
        label_xy=(p[0]+55,p[1]+14) if e['code']==3 else (p[0]+5,p[1]-20)
        d.text(label_xy,'R'+str(e['code']),font=f,fill=(20,30,40))
    for name,n in record['nodes'].items():
        x,y=xy(n['native_yx']); d.ellipse((x-4,y-4,x+4,y+4),fill=(155,25,45))
        label=name.replace('_',' ')
        label_xy=(x+68,y+66) if name=='junction_1' else ((x+66,y-46) if name=='junction_2' else (x+9,y+4))
        if name.startswith('junction'): d.line([(x+5,y),label_xy],fill=(80,80,90),width=1)
        d.text(label_xy,label,font=sm,fill=(30,40,55))
    for label,position in (('Wuran',(240,505)),('Osul',(570,275)),('Carrand',(95,1055))):
        d.text(position,label,font=title,fill=(20,45,60))
    d.text((1340,140),'Measured guide lengths',font=f,fill=(25,45,60)); y=186
    for e in record['reaches']:
        d.rectangle((1340,y+3,1358,y+21),fill=palette[(e['code']-1)%len(palette)])
        d.text((1370,y),f"R{e['code']}   {e['length_km']:.1f} km",font=f,fill=(25,45,60))
        d.text((1340,y+29),e['source'].replace('_',' ')+' →',font=sm,fill=(55,65,75))
        d.text((1340,y+52),e['destination'].replace('_',' '),font=sm,fill=(55,65,75)); y+=98
    for line in ('6 northern receiving mouths bound','to local reaches; 867 family features.','','No common water surface imposed.','Colours divide the existing water.','They add no physical barriers.','','Falls: approved geography retained.','The removed strip stays open.','Brackish flow continues north.','','6 Carrand-side port pixels retain','their local Carrand level binding.'):
        d.text((1340,y),line,font=sm,fill=(35,55,65)); y+=26
    d.text((35,1145),'Paths follow native wet cells. Raster guide lengths are not survey-grade river distances or selected canyon centreline geometry.',font=sm,fill=(45,55,65))
    d.text((35,1180),'Broad corridor sections may contain individual pools and narrower reaches; those physical subdivisions remain to be resolved.',font=sm,fill=(45,55,65))
    im.save(path)


if __name__=='__main__': raise SystemExit(bounded.run(__file__,PROFILE,worker))
