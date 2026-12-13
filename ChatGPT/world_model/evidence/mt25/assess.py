"""Whole-stamp comparison and direction measurements from reopened heights."""
import base64
import numpy as np
from scipy.ndimage import gaussian_filter,distance_transform_edt
from PIL import Image
from show106 import label,grid,shade,BG,INK,ACC

def assess(g,src):
    out=g['out']
    dy,dx=g['ns'],g['ew'][g['core'][0]]
    after=g['z'].copy()
    with np.load(src) as data:
        after[g['stamp']]=data['height']
        np.testing.assert_array_equal(data['native'],g['p'][g['stamp']])
    im=Image.new('RGB',(2300,1440),BG)
    label(im,34,19,'Stamp 106    /    The whole mountain',42,True)
    label(im,35,88,'North up    •    89 × 144 km    •    Identical light and scale    •    Grey marks missing coverage',24)
    stats={}
    maps=[]
    for j,(name,z) in enumerate([('C-021    /    Earlier relief',g['older']),('C-024    /    Previous',g['prior']),('C-025    /    Refined valleys',after)]):
        a=grid(g,z,[1538,2403],[1602,2488])
        mask=~np.isfinite(a)
        if mask.any():a=a[tuple(distance_transform_edt(mask,return_distances=False,return_indices=True))]
        rgb=shade(a,dy,dx)
        rgb[mask]=[220,224,217]
        x=36+j*754
        label(im,x,151,name,29,True,ACC if j==2 else INK)
        im.paste(Image.fromarray(rgb).resize((718,round(718*dy*2880/(dx*2125))),Image.Resampling.LANCZOS),(x,211))
        broad=gaussian_filter(a[::4,::4],(1500/(4*dy),1500/(4*dx)))
        usable=~mask[::4,::4]
        high=(broad>2200)&usable
        y,x=np.nonzero(high)
        eig=np.linalg.eigvalsh(np.cov([x*dx,y*dy]))
        slope=np.gradient(broad,4*dy,4*dx)
        rows=np.arange(len(broad))
        axis=broad.argmax(1)
        offset=np.arange(broad.shape[1])[None,:]-axis[:,None]
        band=(broad[rows,axis][:,None]>2200)&(abs(offset)*dx*4>2000)&(abs(offset)*dx*4<12000)&usable
        metrics={}
        for side,keep in [('west',offset<0),('east',offset>0)]:
            use=keep&band
            outward=np.sign(offset)*slope[1]
            metrics[side+'_fall_m_per_km']=float(np.median(-1000*outward[use]))
            metrics[side+'_descending_pct']=float(100*np.mean(outward[use]<0))
        b=grid(g,z,[1564,2417],[1581,2452])
        metrics['residual_350m_rms']=float(np.sqrt(np.mean((b-gaussian_filter(b,(350/dy,350/dx)))**2)))
        metrics['elongation_above_2200']=float(np.sqrt(eig[1]/eig[0]))
        metrics['area_above_2200_km2']=float(high.sum()*16*dx*dy/1e6)
        stats[name]=metrics
        maps.append(np.where(mask[::3,::3],-9999,gaussian_filter(a,1)[::3,::3]))
    g['save']('FORM.json',stats)
    im.save(out/'RANGE.png')
    im.resize((1150,720),Image.Resampling.LANCZOS).save(out/'range_small.png')
    # Use the same renderer as the detailed crop, on a 3-sample overview.
    html=(g['D']/'terrain.html.in').read_text(encoding='utf8')
    for a,b in [('36.6 × 38.2','89 × 144'),('876','710'),('875','709'),('874','708'),('765','960'),('764','959'),
                ('437.,382.','354.,479.5'),('41.84968,-49.91497','125.54904,-149.74491'),
                ('83.69936','251.09808'),('99.82994','299.48982'),('40000.','110000.'),('52000','187000'),
                ('out float height;','out float height; out float valid;'),('in float height;','in float height; in float valid;'),('height=h(p);','height=h(p); valid=step(0.,height); height=max(height,0.);'),('vec3 n=normalize(normal);','if(valid<.999)discard; vec3 n=normalize(normal);'),
                ('tilt=.42','tilt=.48'),('angle=0,tilt','angle=1.57,tilt'),('angle=x=y=0','angle=1.57;x=y=0')]:
        html=html.replace(a,b)
    for i,k in enumerate([1,2,0]):
        assert maps[k].shape==(960,709)
        html=html.replace('DATA_'+str(i),base64.b64encode(maps[k].astype('<f4').tobytes()).decode('ascii'))
    (out/'RANGE.html').write_text(html,encoding='utf8')






