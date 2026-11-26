"""The single D-58 review sheet, using only the saved D02 panel and its C2 parent."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont

D=Path(__file__).resolve().parent
def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))

def main(out):
    front_path=D/"candidate_r1/out/FRONT.npy"
    raw_hash=hashlib.sha256(front_path.read_bytes()).hexdigest()
    front=read(D/"candidate_r1/out/FRONT.json")
    assert raw_hash==front["sha256"]
    proof=read(D/"verify_r1/out/VERIFY.json")
    assert proof["d02"]["source_sha256"]==raw_hash
    z=np.load(front_path,allow_pickle=False)
    with np.load(D.parent/"rc21/chart_r2/out/CHART.npz") as a:
        base=a["parent_halo_m"][1:-1,1:z.shape[1]+1]
    change=z-base
    sheet=Image.new("RGB",(1320,868),"#faf9f5")
    draw=ImageDraw.Draw(sheet)
    def font(size,bold=False):
        return ImageFont.truetype("C:/Windows/Fonts/"+("arialbd.ttf" if bold else "arial.ttf"),size)
    def label(x,y,s,size=19,bold=False,color="#21312d"):
        draw.text((x,y),s,font=font(size,bold),fill=color)
    label(32,22,"Attempt 24   |   LP-E008 collision front",33,True)
    label(32,68,"Saved D02 terrain at the two drainage witnesses. The D09 stage stopped before assembly.",20)
    xmin,xmax=float(base.min()),float(max(z.max(),base.max()))
    colors=np.array([[46,86,79],[119,147,105],[185,177,129],[167,140,112],[225,224,218]])
    delta_colors=np.array([[242,240,228],[188,215,195],[83,164,145],[25,105,97],[14,67,70]])
    def paint(a,delta=False):
        if delta:
            t=np.clip(a/110,0,1)
            cmap=delta_colors
            shade=1.
        else:
            t=np.clip((a-xmin)/(xmax-xmin),0,1)
            cmap=colors
            dy,dx=np.gradient(a,50.,50.)
            shade=np.clip(.94+.45*(dx+dy)/np.sqrt(1+dx*dx+dy*dy),.54,1.32)[:,:,None]
        rgb=np.stack([np.interp(t,np.linspace(0,1,len(cmap)),cmap[:,i]) for i in range(3)],axis=-1)
        return Image.fromarray(np.clip(rgb*shade,0,255).astype("uint8"))
    label(32,116,"Full D02 extent",18,True)
    label(166,116,"Witness",18,True)
    xcols=(294,632,970)
    for x,head in zip(xcols,("C2 input elevation","Saved D02 elevation","Elevation added")):
        label(x,116,head,19,True)
    rows=front["axis_rows"]
    overview=paint(z).resize((84,630),Image.Resampling.LANCZOS)
    sheet.paste(overview,(42,161))
    for i,(row,witness) in enumerate(zip(rows,("5041","5064"))):
        y=159+318*i
        first=row-150
        view=slice(first,first+300)
        yy=161+round(first/z.shape[0]*630)
        draw.rectangle((40,yy,128,yy+round(300/z.shape[0]*630)),outline="#c45a36",width=3)
        label(166,y+74,"L8 "+witness,19,True)
        label(166,y+105,"Native row",16)
        label(166,y+130,str((row-22)//45+4048),19)
        for xpanel,values,is_change in zip(xcols,(base,z,change),(False,False,True)):
            panel=paint(values[view],is_change).resize((306,236),Image.Resampling.LANCZOS)
            sheet.paste(panel,(xpanel,y))
            draw.rectangle((xpanel-1,y-1,xpanel+306,y+236),outline="#87928a")
            draw.line((xpanel+306,y+117,xpanel+314,y+117),fill="#ba431e",width=3)
        label(294,y+247,"North up. Each window spans about 19 km across and 15 km along the front.",16)
    label(166,780,"Shared elevation scale",16,True)
    label(166,808,f"{xmin:,.0f} to {xmax:,.0f} m   |   Shading shows local slope.",16)
    label(813,780,"Elevation added (m)",16,True)
    for j in range(200):
        col=tuple(int(np.interp(j/199,np.linspace(0,1,5),delta_colors[:,k])) for k in range(3))
        draw.line((813+j,812,813+j,824),fill=col)
    label(813,829,"0",14)
    label(993,829,"110",14)
    path=out/"REVIEW.png"
    sheet.save(path)
    with Image.open(path) as im:
        im.verify()
    (out/"RENDER.json").write_text(json.dumps(dict(layouts=1,width=sheet.width,height=sheet.height,
        candidate_field_sha256=raw_hash,image_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        complete_join=False),indent=2)+"\n",encoding="utf8")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("root","work","out"):
        p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(exist_ok=True)
    main(a.out)
