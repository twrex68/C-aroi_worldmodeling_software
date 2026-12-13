"""Distances in kilometres in the local summit frame. North is positive."""
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image,ImageDraw
from show106 import label,BG,INK,ACC

def backbone(X,Y,peak,field,summit):
    # West-dipping long backslope and steeper, scalloped east front.
    def bend(s,t):
        f=field(s,t)
        return f-f[summit]
    north=Y+.42*bend(4800,5900)+.11*bend(1800,2100)
    axis=np.interp(north,[-80,-53,-39,-22,-12,-5,0,8,16,26,35,51,68,90],
                         [-11,-9,-7,-7,-1,-2,0,4,3,1,6,7,4,1])
    cross=X-axis+.58*bend(6150,5500)+.14*bend(1900,1600)
    d=abs(cross)
    crest=np.interp(north,[-80,-56,-47,-39,-32,-27,-22,-15,-10,-6,-3,0,5,9,14,19,26,32,37,46,55,66,80],
                   [410,700,1340,2170,1720,2460,2810,2350,3150,2920,3280,peak,3100,3330,2670,2860,2260,2780,2460,1860,2010,990,320])
    # Tributary heads are offset on opposing flanks. Spurs broaden and
    # swing away from the divide toward their distal tips.
    east=cross>0
    # Each cut has its own head, bearing, curvature, run and valley width.
    # Overlaps widen confluences instead of adding depth at crossings.
    u=north+1.2*bend(5200,6150)+.33*bend(2100,2400)
    def draws(spec):
        depth=np.zeros_like(d)
        for root,start,angle,turn,span,width,cut in spec:
            t=np.maximum(0,d-start)/span
            offset=u-root-span*(angle*t+turn*t*t)
            profile=np.exp(-.5*(offset/(width*(.45+1.3*t)))**2)
            depth=np.maximum(depth,cut*profile*(1-np.exp(-5*t))*np.exp(-t**3))
        return depth
    left=draws([(-39,2,-.38,.15,18,3,370),(-29,1,-.46,-.24,20,2.3,555),
        (-21,5,.12,-.38,12,2,390),(-14,.3,-.15,-.28,30,4,840),
        (-5,2,-.84,.14,19,1.9,460),(4,.5,.15,-.36,28,3.7,930),
        (11,4,.53,-.23,17,2.5,470),(19,1,.56,.04,25,4.2,680),
        (27,1,.05,.29,12,2,430),(41,1,-.15,-.23,18,3.9,570)])
    right=draws([(-41,2,.65,-.24,15,2.2,440),(-31,.3,-.42,.26,17,2.7,670),
        (-18,1,.36,.12,25,4.6,810),(-9,.7,-.16,.25,18,2.3,485),
        (-2,3,.41,.06,22,3.2,600),(6,.7,.15,-.33,25,3.3,760),
        (15,2,-.31,.08,14,1.8,360),(25,1,.09,-.31,22,4.3,770),
        (37,2,.28,-.17,12,2,380),(48,.5,-.43,.26,12,2.1,505)])
    s=np.where(east,right,left)
    broad=gaussian_filter(crest[:,summit[1]],100)[...,None]
    fall=np.where(east,17+2.8*np.sin(north/7),26+3.4*np.sin(north/11))
    amp=np.exp(-d/fall)
    return 310+amp*((broad-310)+(crest-broad)*np.exp(-d/5)+240*np.tanh(d/5))-s

def sheet(g,arrays,dx,ns,name):
    im=Image.new('RGB',(1860,1190),BG)
    label(im,32,16,'Stamp 106    /    Range structure',36,True)
    label(im,34,69,'North up    •    250 m contours    •    Same elevation colours and horizontal scale    •    No illumination',21)
    for i,(title,a) in enumerate(arrays):
        z=gaussian_filter(a[::4,::4],(750/(4*ns),750/(4*dx)))
        colors=np.array([[215,224,204],[167,190,161],[127,162,141],[218,201,153],[193,151,110],[161,102,73],[255,248,229]])
        rgb=np.stack([np.interp(z,[0,400,800,1400,2100,2800,3700],c) for c in colors.T],axis=-1)
        levels=np.floor(z/250)
        edges=(np.diff(levels,axis=0,prepend=levels[:1])!=0)|(np.diff(levels,axis=1,prepend=levels[:,:1])!=0)
        rgb[edges]*=.61
        x=32+i*610
        label(im,x,123,title,25,True,ACC if i==2 else INK)
        im.paste(Image.fromarray(rgb.astype('uint8')).resize((576,round(576*z.shape[0]*ns/(z.shape[1]*dx))),Image.Resampling.LANCZOS),(x,173))
    label(im,34,1138,'Smoothed over 750 m to isolate major divides. Blank surroundings outside the stamp are excluded from the terrain comparison.',20)
    im.save(g['out']/(name+'.png'))
    im.resize((930,595),Image.Resampling.LANCZOS).save(g['out']/(name+'_small.png'))

