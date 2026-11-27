"""Georeferenced review map primitives. Pixel coordinates refer to native LP centres."""
from functools import lru_cache
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
from scipy.spatial import cKDTree
import cearoi_metric_v1 as metric

from geometry import X0, Y0


PAPER = '#faf8f1'
INK = '#222f2b'
MUTED = '#52635c'
RULE = '#bdc6ba'
LAND = '#ebe9db'
OCEAN = '#dcebed'
WATER = '#8cbabd'
RANGE = '#a0a796'
DISTRICT = '#f5e7bc'
BASE = '#d9be7e'
CANDIDATE = '#e39869'
LIMIT = '#923e21'
SHORE = '#387577'
OUTLINE = '#736348'


@lru_cache(maxsize=60)
def font(size, bold=False, serif=False, italic=False):
    if serif:
        name = 'georgiai' if italic else ('georgiab' if bold else 'georgia')
    else:
        name = 'segoeuii' if italic else ('segoeuib' if bold else 'segoeui')
    return ImageFont.truetype(str(Path('C:/Windows/Fonts')/(name+'.ttf')), size)


def drawtext(pen, xy, text, size, color=INK, **options):
    face = font(size, options.pop('bold', False), options.pop('serif', False), options.pop('italic',False))
    pen.text(xy, text, font=face, fill=color, **options)


def rgb(color):
    return tuple(bytes.fromhex(color.lstrip('#')))


def text_wrap(pen, xy, text, width, size, color=INK, spacing=8):
    face=font(size)
    x,y=xy
    line=''
    for word in text.split():
        value=(line+' '+word).strip()
        if line and pen.textlength(value, font=face)>width:
            drawtext(pen,(x,y),line,size,color)
            y+=size+spacing
            line=word
        else:
            line=value
    if line:
        drawtext(pen,(x,y),line,size,color)
        y+=size+spacing
    return y


def masked_edge(mask):
    return mask & ~ndimage.binary_erosion(mask, border_value=1)


def shore_tree(layers):
    """Distance to the closest classified shore cell of the four individually approved bodies."""
    water = layers['lakes']>0
    y,x = np.nonzero(masked_edge(water))
    lat,lon = layers['reg'].latlon(y+Y0,x+X0)
    return cKDTree(metric.unit_xyz(lat,lon))


def near_lake(tree, reg, y, x):
    lat,lon=reg.latlon(y,x)
    chord,_=tree.query(metric.unit_xyz(lat,lon))
    km=2*metric.RADIUS_KM*np.arcsin(np.clip(chord*.5,0,1))
    return km<=(125*1.609344)


class Map:
    def __init__(self, page, rect, box, layers, selection, tree):
        self.page=page
        self.reg=layers['reg']
        self.box=box
        y0,x0,y1,x1=box
        left,top,right,bottom=rect
        mid_y=(y0+y1)/2
        latitude,_=self.reg.latlon(mid_y,(x0+x1)/2)
        ns,ew=self.reg.step_km(latitude)
        aspect=(x1-x0)*ew/((y1-y0)*ns)
        h=min(bottom-top,(right-left)/aspect)
        w=h*aspect
        self.w,self.h=int(round(w)),int(round(h))
        self.left=int(round((left+right-self.w)/2))
        self.top=int(round((top+bottom-self.h)/2))
        self.right=self.left+self.w
        self.bottom=self.top+self.h
        x=np.floor(x0+((np.arange(self.w)+0.5)/self.w)*(x1-x0)).astype(int)
        y=np.floor(y0+((np.arange(self.h)+0.5)/self.h)*(y1-y0)).astype(int)
        self.ys,self.xs=y,x
        source=np.ix_(y-Y0,x-X0)
        self.display={k:layers[k][source] for k in ('classes','dry','ranges','district','lakes','lp8')}
        self.display['selected']=selection[source]
        m=self.display
        shade=np.empty((self.h,self.w,3),np.uint8)
        shade[:]=rgb(LAND)
        dry=m['dry']
        d=m['district'] & dry
        r=(m['ranges']>0)&dry
        shade[(m['classes']==0)|(m['classes']==1)]=rgb(OCEAN)
        shade[d]=rgb(DISTRICT)
        shade[m['lp8']&dry]=rgb(BASE)
        shade[m['selected']]=rgb(CANDIDATE)
        shade[r]=rgb(RANGE)
        shade[(m['classes']==2)|(m['classes']==3)|(m['lakes']>0)]=rgb(WATER)
        yy,xx=np.indices(d.shape)
        # Hatching identifies the local surface treatment independently of the substrate fill.
        geographic_y,geographic_x=np.meshgrid(y,x,indexing='ij')
        near=near_lake(tree,self.reg,geographic_y,geographic_x) & dry
        hatch=near & ((xx+yy)%12==0)
        shade[hatch]=np.round(shade[hatch].astype(float)*.58+np.array(rgb(SHORE))*.42).astype(np.uint8)
        shade[masked_edge(near)&dry]=rgb('#719997')
        # Outline source geometries distinguish the district assignment from the native lake shore.
        shore=masked_edge(~dry)&ndimage.binary_dilation(dry)
        shade[shore]=rgb('#557e7f')
        shade[masked_edge(m['district'])&dry]=rgb(OUTLINE)
        self.image=Image.fromarray(shade)
        self.draw=ImageDraw.Draw(self.image)
        self.reserved=[]

    def local(self, y,x):
        y0,x0,y1,x1=self.box
        return ((x+.5-x0)*self.w/(x1-x0), (y+.5-y0)*self.h/(y1-y0))

    def surface(self,line):
        # Preserve the district and water clipping even under a multi-pixel cartographic stroke.
        ink=Image.new('L',self.image.size)
        pen=ImageDraw.Draw(ink)
        for chain in line:
            if len(chain)<2:
                continue
            xy=[self.local(y,x) for y,x in chain]
            pen.line(xy,fill=1,width=8,joint='curve')
            pen.line(xy,fill=2,width=4,joint='curve')
        clip=self.display['district'] & self.display['dry'] & (self.display['ranges']==0)
        codes=np.asarray(ink)
        for value,color in [(1,PAPER),(2,LIMIT)]:
            mask=Image.fromarray(((codes==value)&clip).astype(np.uint8)*255)
            self.image.paste(color,(0,0,self.w,self.h),mask)

    def label(self,text,mask,dx=0,dy=0,water=False,size=21):
        """Pick a registered feature anchor and find an unused, bounded position for its label."""
        if not np.any(mask):
            return
        edt=ndimage.distance_transform_edt(mask)
        y,x=np.unravel_index(np.argmax(edt),mask.shape)
        self.label_at(text,x,y,dx,dy,water,size)

    def label_at(self,text,x,y,dx=0,dy=0,water=False,size=21):
        face=font(size,bold=not water,serif=water,italic=water)
        tw=self.draw.textlength(text,font=face)
        a=(x,y)
        candidates=[(dx,dy),(dx,-dy-18),(0,-24),(0,28),(-40,-30),(40,32),(-55,45),(65,-44)]
        for ox,oy in candidates:
            px=np.clip(x+ox,tw/2+7,self.w-tw/2-7)
            py=np.clip(y+oy,size/2+7,self.h-size/2-7)
            box=(px-tw/2-3,py-size/2-3,px+tw/2+3,py+size/2+3)
            if all(box[2]<b[0] or b[2]<box[0] or box[3]<b[1] or b[3]<box[1] for b in self.reserved):
                break
        self.reserved.append(box)
        if math.hypot(px-x,py-y)>25:
            self.draw.line([a,(px,py)],fill=MUTED,width=1)
            self.draw.ellipse((x-2,y-2,x+2,y+2),fill=MUTED)
        self.draw.text((px,py),text,font=face,fill=('#254e51' if water else INK),anchor='mm',stroke_width=2,stroke_fill='#f5f2e8')

    def frame(self,step):
        pen=ImageDraw.Draw(self.page)
        self.page.paste(self.image,(self.left,self.top))
        pen.rectangle((self.left,self.top,self.right-1,self.bottom-1),outline=RULE,width=2)
        y0,x0,y1,x1=self.box
        north,west=self.reg.latlon(y0-.5,x0-.5)
        south,east=self.reg.latlon(y1-.5,x1-.5)
        for lon in range(math.ceil(west/step)*step,math.ceil(east),step):
            x=self.left+(lon-west)*self.w/(east-west)
            if self.left+19<x<self.right-19:
                pen.line((x,self.top-5,x,self.top+3),fill=MUTED)
                drawtext(pen,(x,self.top-8),f'{lon}°E',15,MUTED,anchor='mb')
        for lat in range(math.ceil(south/step)*step,math.ceil(north),step):
            y=self.top+(north-lat)*self.h/(north-south)
            if self.top+12<y<self.bottom-12:
                pen.line((self.left-5,y,self.left+3,y),fill=MUTED)
                drawtext(pen,(self.left-9,y),f'{lat}°N',15,MUTED,anchor='rm')

    def scale(self, length):
        px0,py0=18,self.h-18
        y0,x0,y1,x1=self.box
        y=y0+(py0/self.h)*(y1-y0)-.5
        latitude,_=self.reg.latlon(y,x0)
        _,ew=self.reg.step_km(latitude)
        span=length*self.w/((x1-x0)*ew)
        self.draw.line((px0,py0,px0+span,py0),width=4,fill=INK)
        self.draw.line((px0,py0-6,px0,py0+2),width=2,fill=INK)
        self.draw.line((px0+span,py0-6,px0+span,py0+2),width=2,fill=INK)
        self.draw.text((px0,py0-9),f'{length:,} km',font=font(16,bold=True),fill=INK,anchor='ls',stroke_width=2,stroke_fill=PAPER)
