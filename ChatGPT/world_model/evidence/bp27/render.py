"""Render the one authorized LP block-binding plate after its numerical preflight."""
import json
import math
import traceback

import numpy as np
from PIL import Image, ImageDraw

from cartography import (FJORD,GOLD,H,INK,LAND,OCEAN,OPEN,ORANGE,PAPER,PLAIN,SIZE,SLOPE,STEEP,W,
                         YELLOW,arguments,block_rect,font,scene)
from map_inputs import HERE,digest,read,write

MUTED='#526660'
RULE='#b5c6be'
WET='#a4c8cc'
PANEL_L=76
PANEL_R=1585
PANEL_Y=224


def rgb(color):
    return tuple(bytes.fromhex(color.lstrip('#')))


def text(pen,x,y,words,size=24,kind='regular',color=INK,**opts):
    pen.text((x,y),words,font=font(size,kind),fill=color,**opts)


def draw_labels(im,labels):
    pen=ImageDraw.Draw(im)
    for i in labels:
        x,y=i['xy']
        a,b=i['anchor']
        kind=i['kind']
        if kind=='open':
            ink,back=OPEN,'#fff8fb'
        elif kind=='steep':
            ink,back=SLOPE,'#fff8fb'
        elif kind=='water':
            ink,back='#23585d','#f5f7eb'
        else:
            ink,back=INK,'#f9f5e9'
        if math.hypot(x-a,y-b)>27:
            pen.line((a,b,x,y),fill=ink,width=1)
            pen.ellipse((a-2,b-2,a+2,b+2),fill=ink)
    for i in labels:
        kind=i['kind']
        ink={'open':OPEN,'steep':SLOPE,'water':'#23585d'}.get(kind,INK)
        face='italic' if kind=='water' else ('mono' if kind in ('open','steep') else 'bold')
        size=i['size']
        text(pen,*i['xy'],i['text'],size,face,ink,anchor='mm',stroke_width=2,stroke_fill='#fcf9ef')


def thematic_maps(info,f):
    yy,xx=np.ogrid[:H,:W]
    water=~f['land']
    field=f['fields']['cls']
    base=np.empty((H,W,3),dtype=np.uint8)
    base[:]=rgb(LAND)
    base[water]=rgb(OCEAN)
    base[(field==2)|(field==3)]=rgb(WET)
    base[f['land'] & (f['owners']==0)]=rgb('#e1dfd6')
    left=base.copy()
    source=f['source']
    left[(source&1)>0]=rgb(YELLOW)
    left[source==2]=rgb(ORANGE)
    left[source==4]=rgb('#faf1cb')
    left[source==8]=rgb('#f6e7dd')
    left[(source==4)&((xx+yy)%8<2)]=rgb(GOLD)
    left[((source&8)>0)&((xx-yy)%9<2)]=rgb(FJORD)
    left[f['held']&((xx%5)==0)&((yy%5)==0)]=rgb('#626975')
    left[f['edges']&f['land']]=rgb('#78817a')
    left[f['edges']&water]=rgb('#a8bdb9')
    right=base.copy()
    for i,(_,color) in enumerate(PLAIN.values(),1):
        # Each candidate was measured against D09 plain cells in its own block.
        painted=(f['candidates']==i)&f['land']&(field==12)&f['fields']['land_final'].astype(bool)
        right[painted]=rgb(color)
    right[f['edges']&f['land']]=rgb('#8a9690')
    right[f['edges']&water]=rgb('#b3c7c2')
    images=[Image.fromarray(m) for m in (left,right)]
    pen=ImageDraw.Draw(images[1])
    for _,by,bx in info['above_reference_blocks']:
        b=block_rect(dict(block_y=by,block_x=bx))
        pen.rectangle(b,outline=SLOPE,width=2)
    for r in info['residual_blocks']:
        rect=block_rect(r)
        pen.rectangle(rect,outline='#fffdf7',width=4)
        pen.rectangle(rect,outline=OPEN,width=2)
        # A corner notch keeps the two outlined review classes distinct without color.
        pen.polygon((rect[0],rect[1],rect[0]+6,rect[1],rect[0],rect[1]+6),fill=OPEN)
    draw_labels(images[0],info['left_labels'])
    draw_labels(images[1],info['right_labels'])
    return images


def swatch(pen,x,y,color,label,mode=None):
    top=y+2
    pen.rectangle((x,top,x+42,top+22),fill=color,outline='#a3aaa0',width=1)
    if mode in ('fjord','overlap','rift'):
        for t in range(0,66,8):
            # Clip each diagonal to the symbol box.
            points=[(t,0),(t-22,22)]
            if t>42:
                points[0]=(42,t-42)
            if t<22:
                points[1]=(0,t)
            if 0<=points[0][1]<=22 and 0<=points[1][0]<=42:
                pen.line([(x+(px if mode=='rift' else 42-px),top+py) for px,py in points],
                         fill=GOLD if mode=='rift' else FJORD,width=2)
    if mode=='held':
        for i in range(4,42,7):
            for j in range(4,22,6):
                pen.point((x+i,top+j),fill=INK)
    text(pen,x+56,y,label,23)


def render(info,fields):
    page=Image.new('RGB',SIZE,PAPER)
    pen=ImageDraw.Draw(page)
    text(pen,73,29,'LISHAN  /  PALANTINE',23,'bold',MUTED)
    text(pen,71,58,'Terrain bindings for the LP sheet',59,'serif')
    text(pen,3026,51,'AUTHOR REVIEW',22,'bold',MUTED,anchor='ra')
    text(pen,3026,88,'27 November 2026',23,'regular',MUTED,anchor='ra')
    pen.line((74,138,3025,138),fill=RULE,width=2)
    text(pen,PANEL_L,153,'The author’s terrain regions',35,'serif')
    text(pen,PANEL_R,153,'Plain proposals and open blocks',35,'serif')
    text(pen,PANEL_L,199,'Native coast and lake outlines  ·  gray lines trace all 105 district footprints',18,'regular',MUTED)
    text(pen,PANEL_R,199,'Labels give block row / column  ·  the origin is the northwest corner',18,'regular',MUTED)
    for left,im in zip((PANEL_L,PANEL_R),thematic_maps(info,fields)):
        page.paste(im,(left,PANEL_Y))
        pen.rectangle((left,PANEL_Y,left+W-1,PANEL_Y+H-1),outline='#869991',width=2)
        # Ticks locate each district and review coordinate on the same 96-native-pixel grid.
        for col in range(0,86,10):
            px=left+round(col*96*W/8192)
            pen.line((px,PANEL_Y+H,px,PANEL_Y+H+6),fill=MUTED,width=1)
            text(pen,px+2,PANEL_Y+H+7,str(col),15,'mono',MUTED)
        for row in range(10,79,10):
            py=PANEL_Y+round(row*96*H/7572)
            pen.line((left-7,py,left,py),fill=MUTED,width=1)
            text(pen,left-10,py,str(row),15,'mono',MUTED,anchor='rm')
    y=1608
    text(pen,PANEL_L,y,'Ruled geology',28,'bold')
    text(pen,PANEL_R,y,'Measured D09 plain candidates',28,'bold')
    y+=50
    for x,yy,color,label,mode in [
            (PANEL_L,y,YELLOW,'Uplifted sea bed',None),
            (PANEL_L+463,y,ORANGE,'Surrounding high plains',None),
            (PANEL_L+950,y,'#faf1cb','Depressed rift bed','rift'),
            (PANEL_L,y+46,'#f6e7dd','Fjord country','fjord'),
            (PANEL_L+463,y+46,YELLOW,'Fjord over raised sea bed','overlap'),
            (PANEL_L+950,y+46,'#f1ecde','Fine outline differs','held')]:
        swatch(pen,x,yy,color,label,mode)
    for i,(key,(name,color)) in enumerate(PLAIN.items()):
        suffix=f"  ·  {info['plain_proposal_counts'].get(key,0)}"
        swatch(pen,PANEL_R+(i%3)*475,y+(i//3)*46,color,name+suffix)
    text(pen,PANEL_L,1769,'A finer fjord or rift edge can hold that feature on some cells. The northern overlap keeps both roles.',22,'regular',MUTED)
    text(pen,PANEL_R,1769,'Counts are proposed blocks. Colour follows their original class-12 plain cells. Local rulings take precedence.',21,'regular',MUTED)
    for left in (PANEL_L,PANEL_R):
        pen.line((left,1824,left+W,1824),fill=RULE,width=2)
    text(pen,PANEL_L,1849,'Lake levels and passage',29,'bold')
    text(pen,PANEL_L,1902,'Osul   ≈2,800 ft',30,'serif','#28595b')
    text(pen,PANEL_L+335,1902,'Wuran   ≈2,870 ft',30,'serif','#28595b')
    text(pen,PANEL_L+687,1902,'Carrand   3,000 ft',30,'serif','#28595b')
    text(pen,PANEL_L+1062,1902,'Saral   4,200 ft',30,'serif','#28595b')
    text(pen,PANEL_L,1962,'The waterways must allow powered travel both ways on the Wuran–Osul–Carrand–Saral itinerary.',24)
    text(pen,PANEL_L,2001,'The sole boat barrier is the falls into the sea, where the journey switches to airship.',24)
    text(pen,PANEL_L,2058,'Near Saral the orange high plains reach about 4,800 metres, fading outward into adjoining terrain.',24,'regular','#814c26')
    n=len(info['residual_blocks'])
    text(pen,PANEL_R,1849,f'{n} former high-plain blocks retain unassigned ground',29,'bold',OPEN)
    text(pen,PANEL_R,1899,'Purple, notched boxes locate them. Pink boxes mark slopes above the rolling-plain reference.',22)
    text(pen,PANEL_R,1935,'The table gives the remaining dry-cell count within each purple box. District numbers carry the LP-E prefix.',20,'regular',MUTED)
    entries=info['residual_blocks']
    # The compact index is organized in reading order and uses actual grid addresses.
    ncols=4
    nrows=math.ceil(len(entries)/ncols)
    line_height=29
    for i,r in enumerate(entries):
        col=i//nrows
        row=i%nrows
        label=f"{r['instance'][-3:]}  {r['block_y']:02d}/{r['block_x']:02d}   {r['unresolved_cells']:,} cells"
        text(pen,PANEL_R+col*354,1981+row*line_height,label,20,'mono',OPEN)
    foot=max(2125,1981+nrows*line_height+26)
    if foot+46>page.height:
        extension=Image.new('RGB',(page.width,foot+48),PAPER)
        extension.paste(page)
        page=extension
        pen=ImageDraw.Draw(page)
    pen.line((74,foot,3025,foot),fill=RULE,width=2)
    text(pen,PANEL_L,foot+11,'LP native sheet  ·  north up  ·  96 × 96 native cells per block',17,'regular',MUTED)
    text(pen,3025,foot+11,f"Verified S3 table  {info['table_sha256'][:16]}     /     D-107 and D-109",17,'regular',MUTED,anchor='ra')
    return page


def main():
    args=arguments()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        info,fields=scene()
        verified=read(HERE/'plan_r1/out/MAP_PLAN.json')
        if json.loads(json.dumps(info))!=verified:
            raise ValueError('Numerical plan changed before final rendering')
        plate=render(info,fields)
        out=args.out/'LP_TERRAIN_BINDINGS.png'
        plate.save(out,format='PNG',optimize=True)
        with Image.open(out) as saved:
            saved.load()
            if saved.size!=plate.size or saved.mode!='RGB':
                raise ValueError('PNG readback differs from intended plate')
        write(args.out/'MAP.json',dict(table_sha256=info['table_sha256'],plate_sha256=digest(out),
              preflight_sha256=digest(HERE/'plan_r1/out/MAP_PLAN.json'),
              size_wh=plate.size,instances=info['instances'],owned_blocks=info['owned_blocks'],
              plain_proposal_counts=info['plain_proposal_counts'],labeled_outstanding_high_plain_blocks=len(info['residual_blocks']),
              labeled_blocks_above_rolling_reference=len(info['above_reference_blocks']),real_attempts=0))
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise


if __name__=='__main__':
    main()
