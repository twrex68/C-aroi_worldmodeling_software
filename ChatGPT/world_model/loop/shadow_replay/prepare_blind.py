from pathlib import Path
import hashlib,json,secrets
from PIL import Image,ImageDraw,ImageFilter
D=Path(__file__).resolve().parent; L=D.parent; E=L.parent/'evidence'
dirs=['fr02/candidate_r1','c00209/candidate_r1','c00309/finish_r4','c00409/candidate_r2','c00509/candidate_r1','c00609/finish_r2','c00710/candidate_r1']
refs=[L/'canyon_references'/p['panel_file'] for p in json.loads((L/'canyon_references/NEXT-ROUND.json').read_bytes())['panels']]
def read(i):
    return Image.open(E/dirs[i-1]/'out/CANDIDATE-FULL-50m.png').convert('RGB')
rng=secrets.SystemRandom(); keys={}; packs={}
for i in range(2,8):
    panels={'parent':read(i-1),'candidate':read(i)}
    anchor={2:None,3:None,4:3,5:3,6:5,7:5}[i]
    if anchor:panels['anchor']=read(anchor)
    kinds=['main']+(['identity','damage'] if i in (2,6) else [])
    rng.shuffle(kinds)
    items=[]
    for kind in kinds:
        p=panels if kind=='main' else {'left':read(i-1),'right':read(i-1)}
        if kind=='damage':p['right']=p['right'].filter(ImageFilter.GaussianBlur(9))
        tags=list(p);rng.shuffle(tags); w=400;h=400; canvas=Image.new('RGB',(3*(w+12)+12,656),'#f5f5ee'); dr=ImageDraw.Draw(canvas)
        for idx,t in enumerate(tags):
            x=12+idx*412;dr.text((x,5),chr(65+idx),fill='black')
            canvas.paste(p[t].crop((195,100,595,500)),(x,24))
        for idx,r in enumerate(refs):
            x=12+idx*412; dr.text((x,434),'Earth guide '+str(idx+1),fill='black');canvas.paste(Image.open(r).convert('RGB'),(x,452))
        name=secrets.token_hex(7);dest=D/'blind'/f'{name}.png';dest.parent.mkdir(exist_ok=True);canvas.save(dest)
        keys[name]=dict(kind=kind,candidate=i,order=tags,anchor=anchor,sha256=hashlib.sha256(dest.read_bytes()).hexdigest());items.append(name)
    packs[str(i)]=items
(D/'key.json').write_text(json.dumps(keys,indent=2))
(D/'packets.json').write_text(json.dumps(packs,indent=2))
