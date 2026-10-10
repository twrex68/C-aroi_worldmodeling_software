"""Inspect annotation colours and symbol positions without changing geography."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_flow_guidance_v2.json'
def worker(report):
    cfg=load_json(PROFILE)
    for k in ('author_image','base_plate'):
        if file_identity(ROOT/cfg[k]['path'])['sha256']!=cfg[k]['sha256']: raise ValueError(k)
    with Image.open(ROOT/cfg['author_image']['path']) as im: a=np.array(im.convert('RGB'))
    with Image.open(ROOT/cfg['base_plate']['path']) as im: b=np.array(im.convert('RGB'))
    diff=np.any(a!=b,axis=2); r,g,blue=[a[:,:,i].astype(float) for i in range(3)]
    candidate=diff&(r>150)&(r>g*1.35)&(r>blue*1.35)
    lab,n=ndi.label(candidate); components=[]
    for i,sl in enumerate(ndi.find_objects(lab),1):
        if sl is None: continue
        yy,xx=np.nonzero(lab[sl]==i)
        if len(yy)<10: continue
        y=yy+sl[0].start; x=xx+sl[1].start
        components.append({'pixels':len(y),'bbox_xyxy':[int(x.min()),int(y.min()),int(x.max()),int(y.max())],
            'centre_xy':[float(x.mean()),float(y.mean())],'median_rgb':np.median(a[y,x],axis=0).tolist()})
    probes={}
    for name,(x0,y0,x1,y1) in cfg['symbol_search_regions_px'].items():
        vals=a[y0:y1,x0:x1].reshape(-1,3); colours,counts=np.unique(vals,axis=0,return_counts=True); idx=np.argsort(counts)[-6:][::-1]
        probes[name]=[{'rgb':colours[i].tolist(),'count':int(counts[i])} for i in idx]
    write_new_json(report,{'passed':True,'image_shape':list(a.shape),'red_components':sorted(components,key=lambda c:-c['pixels'])[:12],'roi_colours':probes})
if __name__=='__main__': raise SystemExit(bounded.run(__file__,PROFILE,worker))
