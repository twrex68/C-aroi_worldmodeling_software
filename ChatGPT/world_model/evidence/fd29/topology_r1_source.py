"""Compare the original red/orange markings of the F4/F5 crossover before independent organic bending."""
import argparse,gzip
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
import os,traceback
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from inlet import E,atlas,save,NativeTransform

def dense(line,spacing=.14):
    a=np.asarray(line,float)
    return np.vstack([np.linspace(x,y,max(2,int(np.ceil(np.linalg.norm(y-x)/spacing))+1))[:-1] for x,y in zip(a,a[1:])]+[a[-1:]])

def segment_source(c):
    return [dense(c['main_poly_native'])]+[dense(b['poly_native']) for b in c['branches'] if len(b['poly_native'])]

def duration(stats):return np.percentile(stats,[0,50,90,95,99,100]).tolist()

def run(args):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[80,4650,3270,8100],root=data)
    store=Path(load_json(atlas.POLICY)['destination']);registration=load_json(store/'restart/fjords/s13/plate-registration.json')
    spec=spec_from_file_location('original_marks',E/'fb28/plan.py');art=module_from_spec(spec);spec.loader.exec_module(art)
    verified=load_json(E/'fb28/plan_r5/out/SOURCE.json')['per_plate'];src={};ink={};info={}
    for k,cid in [('LP-F4',230),('LP-F5',178)]:
        rr=next(r for r in registration if r['id']==k);p=store/'restart/fjords/s13/plates';pr=p/f'{k}-pristine.png';mark=p/f'{k}-marked.png'
        assert file_identity(mark)==verified[k]['marked'] and file_identity(pr)==verified[k]['pristine']
        nb=rr['native_bbox'];up=rr['upsample'];assert up==2
        raw=art.pixel_masks(pr,mark,nb,up);extf=data/art.ARCH/'extractions'/f'{k}_extracted.json';assert file_identity(extf)==verified[k]['extraction']
        ex=load_json(extf,max_bytes=90*1024**2);c=next(cc for cc in ex['red']['components'] if cc['component_id']==cid)
        src[k]=segment_source(c)
        # Same native cells and half-cell original paint pixels on both plates; unambiguously overlapping map, including the mouth and dry junctions.
        lo,le=1025,6253;hi,rt=1293,6342
        sl=np.s_[(lo-nb['y0'])*up:(hi-nb['y0'])*up,(le-nb['x0'])*up:(rt-nb['x0'])*up]
        ink[k]=[mask[sl].copy() for mask in raw];info[k]=dict(component=cid,branches=len(src[k])-1,points=len(src[k][0]),first_and_last=c['main_poly_native'][::len(c['main_poly_native'])-1],marked_sha256=verified[k]['marked']['sha256'])
    a,b=src['LP-F4'],src['LP-F5']
    tf=NativeTransform.from_json(data/atlas.FRAME);step=np.array(tf.step_km(tf.latlon(1120,6290)[0]))
    tree=cKDTree(np.vstack(a)*step);owners=np.repeat(np.arange(len(a)),[len(s) for s in a]);matches=[]
    for f,line in enumerate(b):
        dist,pos=tree.query(line*step)
        prim=np.bincount(owners[pos],minlength=len(a))
        matches.append(dict(f5_line=f,first_and_last=line[[0,-1]].tolist(),nearest_f4_line_length_fractions={str(j):float(val/len(line)) for j,val in enumerate(prim) if val},
            original_stroke_distance_to_f4_km=duration(dist),within_1_km=float(np.mean(dist<=1)),within_3_km=float(np.mean(dist<=3))))
    x,y=ink['LP-F4'],ink['LP-F5'];colors=[]
    for name,p,q in zip(['red','orange'],x,y):
        # A literal pasted section can have a small integer translation on the equal-scale marking plates.
        best=(-1,None,None);zero=None
        for dy in range(-12,13):
            for dx in range(-12,13):
                shifted=ndimage.shift(q.astype('uint8'),(dy,dx),order=0,mode='constant',prefilter=False).astype(bool)
                aa=p[14:-14,14:-14];bb=shifted[14:-14,14:-14];intersection=np.count_nonzero(aa&bb)
                score=2*intersection/max(np.count_nonzero(aa)+np.count_nonzero(bb),1)
                if dy==dx==0:zero=score
                if score>best[0]:best=(score,dy,dx)
        colors.append(dict(colour=name,registered_direct_exact_pixel_Dice=zero,best_exact_pixel_Dice=best[0],offset_panel_pixels=[best[1],best[2]],
                overlapping_changed_pixels=int(np.count_nonzero(p&q)),F4_changed_pixels=int(p.sum()),F5_changed_pixels=int(q.sum())))
    # Independently compare each reconstructed red centre along and next to the actual same-colour paint.
    field4=np.ones_like(x[0],bool);field4[x[0]]=False
    gap=ndimage.distance_transform_edt(field4,sampling=step/2)
    lp=b[0];idx=np.rint((lp-[lo,le])*2).astype(int);inside=np.all((idx>=0)&(idx<gap.shape),axis=1)
    stats=duration(gap[tuple(idx[inside].T)])
    save(args.out/'TOPOLOGY.json',dict(original_sources=info,common_patch_native_yx=[lo,le,hi,rt],source_colour_comparison=colors,
         f5_red_lines_to_f4_red_component=matches,f5_main_to_any_F4_red_ink_km=stats))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ('out','work','root'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True)
    try:run(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
