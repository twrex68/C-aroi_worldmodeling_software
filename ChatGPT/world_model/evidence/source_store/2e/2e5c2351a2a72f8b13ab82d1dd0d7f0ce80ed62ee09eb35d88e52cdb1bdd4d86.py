"""Independent raw membership scan and monolithic component proofs."""
import faulthandler
faulthandler.enable(all_threads=True)
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from carrand_source_context_v1 import Members
PROFILE=PKG/'profiles/carrand_raw_stamps_verified_v1.json'


def worker(report):
    cfg=load_json(PROFILE)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    control=read(cfg['inputs']['candidate']);h,w=control['native_shape']
    data={k:arrays(r['payload']) for k,r in control['stamps'].items()};checks={};proofs={}
    stream=Members(dict(cls=(ROOT/cfg['inputs']['partition']['path'],'cls'),lake=(ROOT/cfg['inputs']['partition']['path'],'lake_id'),bits=(ROOT/cfg['inputs']['aux']['path'],'protect')))
    for y in range(0,h,91):
        n=min(91,h-y);raw=stream.rows(n)
        for key,code in (('lone',5),('hill',6)):
            a=data[key];i,j=np.searchsorted(a['native_index'],[y*w,(y+n)*w]);local=np.flatnonzero(raw['cls']==code)
            assert np.array_equal(a['native_index'][i:j],local+y*w),(key,y,'membership')
            expected=((raw['bits'].ravel()[local]&0xbf)>0)|(raw['lake'].ravel()[local]>0)
            assert np.array_equal(a['source_protect'][i:j],expected),(key,y,'protect')
    stream.close()
    checks['every_raw_class5_and_class6_cell_present_exactly_once']=True
    checks['every_original_protection_bit_and_lake_exclusion_exact']=True
    z=np.load(ROOT/cfg['inputs']['z13']['path'],mmap_mode='r',allow_pickle=False)
    ref=np.load(ROOT/cfg['inputs']['reference']['path'],mmap_mode='r',allow_pickle=False)
    for key,a in data.items():
        idx=a['native_index'];labels=a['stamp_label'];rows=control['stamps'][key]['components']['records']
        counts=np.bincount(labels);previous=-1;largest=0
        for r in rows:
            y0,y1,x0,x1=r['bbox'];b=[max(0,y0-1),min(h,y1+1),max(0,x0-1),min(w,x1+1)]
            i,j=np.searchsorted(idx,[b[0]*w,b[1]*w]);ys,xs=np.divmod(idx[i:j],w);keep=(xs>=b[2])&(xs<b[3])
            ids=idx[i:j][keep];yy,xx=ys[keep]-b[0],xs[keep]-b[2]
            mask=np.zeros((b[1]-b[0],b[3]-b[2]),bool);mask[yy,xx]=True
            lab,n=ndi.label(mask,np.ones((3,3),bool));seed_y,seed_x=divmod(r['first'],w)
            selected=lab[yy,xx]==lab[seed_y-b[0],seed_x-b[2]]
            assert np.array_equal(selected,labels[i:j][keep]==r['label']),(key,r['label'],'connected component')
            own=ids[selected];gy,gx=np.divmod(own,w);zz=z[gy,gx];rr=ref[gy,gx]
            assert len(own)==r['px']==counts[r['label']] and int(own[0])==r['first']>previous
            assert [int(gy.min()),int(gy.max())+1,int(gx.min()),int(gx.max())+1]==r['bbox']
            assert int(gy.sum())==r['sum_y'] and int(gx.sum())==r['sum_x']
            assert float(zz.min())==r['z13_min'] and float(zz.max())==r['z13_max'] and float(rr.max())==r['reference_max']
            assert np.isfinite(zz).all() and np.isfinite(rr).all()
            previous=r['first'];largest=max(largest,mask.size)
        for name in ('monolithic_components_and_no_omitted_neighbours','global_first_cell_label_order','all_counts_and_coordinate_sums','all_native_bboxes','all_original_height_extrema','all_height_inputs_finite'):
            checks[key+'_'+name]=True
        proofs[key]=dict(components=len(rows),cells=len(idx),protected_cells=int(a['source_protect'].sum()),maximum_proof_rectangle_cells=largest)
    dest=report.parent/'CARRAND_RAW_STAMPS_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=True,inputs=cfg['inputs'],checks=checks,proofs=proofs,
        scope='Every raw cell and protection flag compared with a separately streamed source scan; every complete component independently labelled with all same-class neighbours in its one-cell halo. Full source-height extrema recomputed from original arrays.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
