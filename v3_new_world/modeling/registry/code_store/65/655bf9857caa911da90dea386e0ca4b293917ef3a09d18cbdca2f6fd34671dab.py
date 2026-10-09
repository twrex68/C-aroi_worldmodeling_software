"""Legible audit review maps from saved coarse evidence; no terrain changes."""
from pathlib import Path
import argparse
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from audit_district_transitions_20260920_v1 import COLORS, components

NAMES={1:'D01 Alpine / branching massif',2:'D04 Trellis candidate',3:'D05 Dissected uplands',
4:'D07 Rift highlands',5:'D08 Plateau / escarpment',6:'D09 Quiet veined plain',
7:'D13 Lake-rich lowland',8:'D15 Fjord coast',9:'D16 Rocky coastal mosaic',
10:'D02 Collision front',11:'D03 Marginal cordillera',12:'D11 Piedmont',
13:'D12 Intermontane floor',14:'D14 Highland lake system',15:'D17 Lake / river-margin lowland',
16:'D06 Basin and range'}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--audit',required=True);a=ap.parse_args()
    audit=Path(a.audit);out=audit/'review_maps_v2';out.mkdir(exist_ok=False)
    report=json.loads((audit/'audit_results.json').read_text());images=[]
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',15)
    small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',12)
    bold=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',22)
    for row in report['sheets']:
        slug=row['sheet']
        with np.load(audit/f'{slug}_audit_fields.npz') as f:
            d=f['district'];ii=f['instance'];land=f['land_pixels'];missing=f['missing_instance']
        s=11;h,w=d.shape; rgb=np.zeros((h,w,3),np.uint8)
        for c,color in COLORS.items():rgb[d==c]=color
        canvas=Image.new('RGB',(w*s+365,max(h*s+105,740)),(249,247,241))
        canvas.paste(Image.fromarray(rgb).resize((w*s,h*s),Image.Resampling.NEAREST),(0,85))
        dr=ImageDraw.Draw(canvas)
        dr.text((12,10),slug.upper().replace('_',' ')+' | district boundary review',font=bold,fill='black')
        dr.text((12,42),f"{row['instances']} instances | {row['adjacency_pairs']} neighbouring pairs | {row['missing_instance_blocks']} blocks without an instance",font=font,fill='black')
        dr.text((12,64),'Coarse input audit; coloured flags do not establish physical terrain defects.',font=small,fill='black')
        for y,x in zip(*np.nonzero((land>0)&(d==0))):
            dr.rectangle((x*s,y*s+85,(x+1)*s-1,(y+1)*s+84),outline=(220,60,170),width=2)
        for y,x in zip(*np.nonzero(missing)):
            dr.rectangle((x*s,y*s+85,(x+1)*s-1,(y+1)*s+84),fill=(235,20,40))
        for ident in np.unique(ii[ii>0]):
            parts=components(ii==ident)
            for part in parts[1:]:
                for y,x in part:dr.rectangle((x*s,y*s+85,(x+1)*s-1,(y+1)*s+84),outline='black',width=2)
        for axis in (0,1):
            aa,bb=(ii[:-1],ii[1:]) if axis==0 else (ii[:,:-1],ii[:,1:])
            for y,x in zip(*np.nonzero((aa!=bb)&(aa>0)&(bb>0))):
                line=(x*s,(y+1)*s+85,(x+1)*s,(y+1)*s+85) if axis==0 else ((x+1)*s,y*s+85,(x+1)*s,(y+1)*s+85)
                dr.line(line,fill=(65,65,65))
        for ident in np.unique(ii[ii>0]):
            cells=np.argwhere(ii==ident);mid=cells.mean(0);y,x=cells[np.argmin(((cells-mid)**2).sum(1))]
            dr.text((x*s-9,y*s+85),f'E{ident:03}',font=small,fill='black',stroke_width=1,stroke_fill='white')
        lx=w*s+14
        for j,t in enumerate(['Red: class with no instance record','Magenta: native land in class-0 block','Black boxes: disconnected fragments','Grey lines: neighbouring instances','All joins still lack boundary contracts']):
            dr.text((lx,96+j*23),t,font=font,fill='black')
        for j,(c,name) in enumerate(NAMES.items()):
            y=245+j*25
            dr.rectangle((lx,y,lx+17,y+15),fill=COLORS[c]);dr.text((lx+26,y-1),name,font=font,fill='black')
        dr.text((lx,668),'v6 districts / v13 treatment / partition v3',font=small,fill=(70,70,70))
        dr.text((lx,689),'Read the audit before changing a class.',font=font,fill='black')
        path=out/f'{slug}_review.png';canvas.save(path);images.append(path)
    for start in range(0,len(images),4):
        page=Image.new('RGB',(1800,1550),(249,247,241))
        for j,path in enumerate(images[start:start+4]):
            with Image.open(path) as im:
                im.thumbnail((890,765));page.paste(im,((j%2)*900,(j//2)*775))
        page.save(out/f'contact_{start//4+1:02}.png')
    (out/Path(__file__).name).write_bytes(Path(__file__).read_bytes())
    print(out)


if __name__=='__main__':main()
