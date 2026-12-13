"""Identify duplicate source strokes by exact registered ink and retain independently required children."""
import argparse
from collections import defaultdict,Counter
from importlib.util import spec_from_file_location,module_from_spec
import gzip,json,os,re,traceback
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.safe_io import load_json,file_identity
from inlet import HERE,E,atlas,save,NativeTransform,SOURCE
from topology import dense

INDEX='restart/fjords/s13/f4-f5-989-1192-crossover-v1.json'
RELEASE='lp-fjord-f4-f5-989-1192-crossover-v1'
A,B=5218,6359

def identify(r):
    txt=r['provenance']
    colour,cid=re.search(r'(red|orange) component (\d+)',txt).groups()
    side=re.search(r"own (?:sub-)?branch (\d+)",txt)
    return re.search(r"plate (LP-F\d+)",txt).group(1),colour,int(cid),int(side.group(1)) if side else 0

def run(args):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    store=Path(load_json(atlas.POLICY)['destination']);policy=load_json(atlas.POLICY);tr=NativeTransform.from_json(base/atlas.FRAME)
    prog=load_json(store/'restart/fjords/s13/network.json')
    with np.load(store/SOURCE) as z:
        P={k:z[k] for k in ('root_index','parent_index','source_role','feature_id','plate','feature_offsets','native_yx','chainage_m','source_start_m','width_m','stage_m','floor_m','grade_m_per_km')}
    root=P['root_index'];par=P['parent_index'];roles=P['source_role'];family=np.flatnonzero(root==B);auth=family[roles[family]<=4];off=P['feature_offsets']
    meta={};by_source=defaultdict(dict)
    for k in prog['chunks']:
        a=k['first'];b=k['stop']
        if not (roles[a:b]<=4).any():continue
        with gzip.open(store/f'drainage/fjords/s13/chunks/{a:06d}/attributes.json.gz','rt') as f:rows=json.load(f)
        for n,r in enumerate(rows):
            if r['tier']!='authored_stroke':continue
            i=a+n;key=identify(r);meta[i]=key;by_source[key[:3]][key[3]]=i
    spec=spec_from_file_location('crossover_ink_reference',E/'fb28/plan.py');art=module_from_spec(spec);spec.loader.exec_module(art)
    checks=load_json(E/'fb28/plan_r5/out/SOURCE.json')['per_plate'];registry=load_json(store/'restart/fjords/s13/plate-registration.json')
    ext={};masks={};bounds={}
    for plate in ('LP-F4','LP-F5'):
        d=next(q for q in registry if q['id']==plate);nb=d['native_bbox'];bounds[plate]=np.array([nb['y0'],nb['x0']]);assert d['upsample']==2
        p=store/'restart/fjords/s13/plates';pr=p/f'{plate}-pristine.png';mark=p/f'{plate}-marked.png'
        assert file_identity(pr)==checks[plate]['pristine'] and file_identity(mark)==checks[plate]['marked']
        masks[plate]=art.pixel_masks(pr,mark,nb,2)
        src=base/art.ARCH/'extractions'/f'{plate}_extracted.json';assert file_identity(src)==checks[plate]['extraction']
        dd=load_json(src,max_bytes=90*1024**2)
        ext[plate]={c:{r['component_id']:r for r in dd[c]['components']} for c in ('red','orange')}
    shift=(bounds['LP-F5']-bounds['LP-F4'])*2+[3,0]
    cross={};components=[];cases=[]
    def keep_line(rec,n):return rec['main_poly_native'] if n==0 else rec['branches'][n-1]['poly_native']
    for k,col in enumerate(('red','orange')):
        p,q=masks['LP-F4'][k],masks['LP-F5'][k]
        iterations=2 if col=='red' else 3;stencil=np.ones((3,3),bool)
        label4,_=ndimage.label(ndimage.binary_closing(p,structure=stencil,iterations=iterations),structure=stencil)
        label5,_=ndimage.label(ndimage.binary_closing(q,structure=stencil,iterations=iterations),structure=stencil)
        windows=ndimage.find_objects(label5)
        for number in sorted({meta[i][2] for i in auth if meta[i][:2]==('LP-F5',col)}):
            key=('LP-F5',col,number);sl=windows[number-1];orig=label5[sl]==number
            rec=ext['LP-F5'][col][number];assert int(orig.sum())==rec['size_px']
            iy,ix=np.where(orig&q[sl]);iy+=sl[0].start;ix+=sl[1].start
            yy,xx=iy+shift[0],ix+shift[1]
            inmap=(yy>=0)&(xx>=0)&(yy<p.shape[0])&(xx<p.shape[1])
            eligible=np.flatnonzero(inmap);hits=eligible[p[yy[eligible],xx[eligible]]]
            matches=Counter(map(int,label4[yy[hits],xx[hits]]));matching=sorted(m for m in matches if m>0)
            targets={j for m in matching for j in by_source.get(('LP-F4',col,m),{}).values()}
            exact=len(hits)==len(iy) and sum(matches[m] for m in matching)==len(iy)
            record=dict(plate='LP-F5',colour=col,component=number,source_raw_ink_pixels=len(iy),translated_in_f4=int(inmap.sum()),
                exact_same_colour_f4_pixels=len(hits),f4_component_matches=dict(matches),full_component_entirely_ink_identical=exact,
                compiled_f4_feature_slots=sorted(targets),compiled_f5_source_slots=sorted(by_source[key].values()))
            components.append(record)
            if not exact or not targets:continue
            pts=[];which=[]
            for m in matching:
                for n,j in by_source.get(('LP-F4',col,m),{}).items():
                    line=dense(keep_line(ext['LP-F4'][col][m],n));pts.append(line);which.extend([j]*len(line))
            step=tr.step_km(tr.latlon(*(np.mean(np.vstack(pts),axis=0)))[0]);tree=cKDTree(np.vstack(pts)*step);which=np.array(which)
            for n,j in by_source[key].items():
                line=dense(keep_line(rec,n))+[1.5,0]
                dist,pos=tree.query(line*step)
                counts=Counter(map(int,which[pos]));cross[j]=sorted(counts)
                cases.append(dict(f5_slot=j,id=str(P['feature_id'][j]),colour=col,component=number,subpath=n,
                    canonical_f4_slots=sorted(counts),current_f4_roots=sorted({int(root[q]) for q in counts}),compared_skeleton_samples=len(line),
                    f4_support_by_source_slot=dict(counts),p95_registered_skeleton_distance_km=float(np.percentile(dist,95))))
        del label4,label5
    # Provenance, not just inherited root membership, distinguishes originals from proposed offspring.
    omit=set()
    for i in family:
        j=int(i)
        while roles[j]>=5:
            j=int(par[j])
            assert j>=0
        if j in cross:omit.add(int(i))
    save(args.out/'COMPONENTS.json',dict(components=components,original_family_size=len(family),source_counts=dict(Counter(meta[i][0] for i in auth)),omit_count=len(omit),red_match=cross.get(B)))
    assert B in omit and set(cross[B])&{A}
    surviving=[int(i) for i in family if i not in omit];rebind=[]
    for i in surviving:
        if par[i] not in omit:continue
        old=int(par[i]);j=old
        while j not in cross:j=int(par[j]);assert j>=0
        options=cross[j];a,b=off[i:i+2];m=P['source_start_m'][i]
        old_d=P['chainage_m'][a:b];k=int(np.argmin(abs(old_d-m)));mouth=P['native_yx'][a+k]
        assert abs(old_d[k]-m)<1e-5
        step=np.array(tr.step_km(tr.latlon(*mouth)[0]));targs=[]
        for target in options:
            aa,bb=off[target:target+2];v=P['native_yx'][aa:bb];vec=np.diff(v,axis=0);den=np.sum((vec*step)**2,axis=1)
            frac=np.clip(np.sum((mouth-v[:-1])*vec*step**2,axis=1)/np.maximum(den,1e-15),0,1)
            hit=v[:-1]+frac[:,None]*vec;sep=np.linalg.norm((hit-mouth)*step,axis=1);q=int(np.argmin(sep))
            targs.append((float(sep[q]),target,q,float(frac[q]),hit[q]))
        gap,target,q,frac,c=targs[min(range(len(targs)),key=lambda j:targs[j][0])];at=off[target]+q
        zz=float(P['floor_m'][at]+frac*(P['floor_m'][at+1]-P['floor_m'][at]));stage=float(P['stage_m'][target])
        rebind.append(dict(feature_index=i,id=str(P['feature_id'][i]),source=list(meta.get(i,())),previous_parent=old,
            receiver_feature_index=target,receiver_feature_id=str(P['feature_id'][target]),receiver_point_yx=c.tolist(),
            final_profile_segment_index=q,final_profile_segment_fraction=frac,source_mouth_yx=mouth.tolist(),gap_km=gap,
            active_receiving_stage_m=stage,active_receiving_floor_m=zz,existing_source_start_m=float(m),
            seaward_to_source_native_yx=[c.tolist(),mouth.tolist()],target_basis='Nearest surviving geometric station on the exactly matched F4 subnetwork of the original F5 parent.'))
    for i in surviving:
        j=i
        while j not in {r['feature_index'] for r in rebind}:
            j=int(par[j]);assert j in surviving
    body=dict(schema='lp-fjord-f4-f5-989-1192-crossover-v1',source_profile=SOURCE,source_profile_identity=file_identity(store/SOURCE),
        map_authority='R135 mapped plate crossover copy; exact shifted raw colour validation per component. F4 is the longer source through the western F5 panel edge.',
        physical_group_root=A,archival_duplicate_root=B,overlap_native_registration_shift_F5_to_F4=[1.5,0],
        primary_ink_checked={k:checks[k]['marked'] for k in ('LP-F4','LP-F5')},source_component_comparison=components,duplicate_authored_subpaths=cases,
        original_five_plate_attributes_unchanged=True,original_family_members=len(family),omit_slots=sorted(omit),retained_family_slots=surviving,
        suppressed_generated_descendants=sum(roles[i]>=5 for i in omit).item(),retained_own_authored=[dict(feature_index=i,id=str(P['feature_id'][i]),provenance=list(meta[i])) for i in surviving if i in meta],
        rebind_features=rebind,retained_other_families='All current source entries outside this exact slot list are retained; the F4 registered controls provide the full inland continuation.')
    save(args.out/'CROSSWALK.json',body)
    # Preserve an incomplete component comparison as a proposal if geometric targets for retained children exceed the shoreline-normalization corridor.
    if any(r['gap_km']>25 for r in rebind):raise ValueError('Retained child would leave the authorized short shoreline-normalization corridor.')
    receipt=publish(store,RELEASE,{INDEX:(args.out/'CROSSWALK.json',file_identity(args.out/'CROSSWALK.json'))},dict(omit=len(omit),retained=len(surviving),grounded_rebinds=len(rebind)),policy,args.work)
    save(args.out/'BUILD.json',dict(manifest=receipt['manifest'],sha256=receipt['sha256'],index=INDEX))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ('out','work','root'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True);a.work.mkdir(exist_ok=True,parents=True)
    try:run(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
