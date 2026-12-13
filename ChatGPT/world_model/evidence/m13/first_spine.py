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
    u=north+np.where(east,-.34,.54)*d+1.75*np.sin(north/9)*np.tanh(d/8)
    west=np.interp(u,[-82,-48,-40,-34,-29,-22,-17,-11,-7,-1,3,10,17,20,29,37,43,57,74],
                   [0,150,-320,180,-270,290,-330,195,-520,320,-380,295,-570,210,-340,300,-290,180,0])
    front=np.interp(u,[-88,-52,-39,-30,-24,-15,-10,-4,1,7,13,18,26,33,40,46,52,65,86],
                   [0,-80,190,-300,180,-520,235,-220,170,-510,260,-380,290,-400,110,-225,110,-90,0])
    s=np.where(east,front,west)
    broad=gaussian_filter(crest[:,summit[1]],100)[...,None]
    fall=np.where(east,17+2.8*np.sin(north/7),26+3.4*np.sin(north/11))
    amp=np.exp(-d/fall)
    return 310+amp*((broad-310)+(crest-broad)*np.exp(-d/5)+s*2.25*np.tanh(d/5))

def sheet(g,arrays,dx,ns,name):
    im=Image.new('RGB',(1860,1110),BG)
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
    label(im,34,1042,'Smoothed over 750 m to isolate major divides. Blank surroundings outside the stamp are excluded from the terrain comparison.',20)
    im.save(g['out']/(name+'.png'))
    im.resize((930,555),Image.Resampling.LANCZOS).save(g['out']/(name+'_small.png'))
