"""Read-only diagnosis of native northern water connectivity."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_reaches_v1.json'

def worker(report):
    cfg=load_json(PROFILE)
    for k,v in cfg['inputs'].items():
        if file_identity(ROOT/v['path'])['sha256']!=v['sha256']: raise ValueError(k)
    with np.load(ROOT/cfg['inputs']['source_view']['path'],allow_pickle=False) as a: water=a['water_feature_id']
    with np.load(ROOT/cfg['inputs']['patch']['path'],allow_pickle=False) as a: wet=a['wet_after']; remove=a['remove_artificial_barrier']
    oy,ox=cfg['origin_yx']; gy=np.arange(water.shape[0])[:,None]+oy; gx=np.arange(water.shape[1])[None,:]+ox
    ya,yb,xa,xb=cfg['approach_analysis_bbox_y0_y1_x0_x1']
    domain=(water==5)|remove|(wet&(gy>=ya)&(gy<yb)&(gx>=xa)&(gx<xb))
    falls=load_json(ROOT/cfg['inputs']['falls_control']['path']); head=np.rint(falls['falls']['course_native_yx'][0]).astype(int)-[oy,ox]
    masks=load_json(ROOT/cfg['inputs']['mask_profile']['path']); result={}
    for connectivity in (1,2):
        lab,n=ndi.label(domain,structure=ndi.generate_binary_structure(2,connectivity)); sink=int(lab[tuple(head)])
        counts=np.bincount(lab.ravel()); ports={}
        for code,p in enumerate(masks['proposed_mouth_cuts'],1):
            a,b=p['span']; sel=(water==5)&ndi.binary_dilation(water==code,structure=ndi.generate_binary_structure(2,1))
            if p['axis']=='row': sel &= (gy==p['at'])&(gx>=a)&(gx<=b)
            else: sel &= (gx==p['at'])&(gy>=a)&(gy<=b)
            labels,ct=np.unique(lab[sel],return_counts=True)
            ports[p['lake']]={str(int(l)):{'port_cells':int(v),'component_cells':int(counts[l]),'connected_to_falls':int(l)==sink} for l,v in zip(labels,ct)}
        result[str(4 if connectivity==1 else 8)]={'components':int(n),'sink_label':sink,'sink_cells':int(counts[sink]),
            'largest_components':sorted([{'label':int(i),'cells':int(v)} for i,v in enumerate(counts) if i],key=lambda a:-a['cells'])[:10],'ports':ports}
        if connectivity==1:
            bridges=[]
            for sy,sx in ((1,1),(1,-1)):
                yy,xx=np.nonzero(domain); qy,qx=yy+sy,xx+sx; valid=(qy<water.shape[0])&(qx>=0)&(qx<water.shape[1]); yy,xx,qy,qx=yy[valid],xx[valid],qy[valid],qx[valid]
                bad=domain[qy,qx]&(lab[yy,xx]!=lab[qy,qx])
                for y,x,q,r in zip(yy[bad],xx[bad],qy[bad],qx[bad]):
                    bridges.append({'a':[int(y+oy),int(x+ox)],'b':[int(q+oy),int(r+ox)],'components':[int(lab[y,x]),int(lab[q,r])],
                        'water_codes':[int(water[y,x]),int(water[q,r])]})
            result['corner_contacts']=bridges
    write_new_json(report,{'passed':True,'scope':'Connectivity diagnosis only; does not repair or approve native water joins','domain_cells':int(domain.sum()),'diagnosis':result})

if __name__=='__main__': raise SystemExit(bounded.run(__file__,PROFILE,worker))
