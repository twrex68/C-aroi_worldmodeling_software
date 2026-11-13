"""Bounded support-only diagnostic using existing shared descriptor helpers."""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
import numpy as np
from scipy import ndimage
from world_model.district_descriptors import _inner,MW_WINDOWS,HURST_LAGS_M
from world_model.reference_use import _span_mask
ap=argparse.ArgumentParser()
for k in ('root','work','out','manifest'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir()
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
R=a.root;read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
c=read(a.manifest);report=read(R/c['source_report']);p=R/c['mapping_masks']
assert sha(p)==report['mapping_masks_sha256']
with np.load(p) as z:q={k:z[k] for k in z.files}
assert not q['qualified_measurement_support'].any()
targets=read(R/c['fan_table']);by_id={r['objectid']:r for r in targets}
rows=[];masks={};spacing=float(report['transform'][0]);assert spacing==50
sets=[('all_fan_candidate',q['dual_fan_candidate']),('all_bedrock_candidate',q['bedrock_candidate'])]
sets.extend((f'fan_{i}',q['dual_fan_candidate']&(q['unit_id']==i)) for i in c['fan_ids'])
for name,m in sets:
    assert not np.any(m&~q['study']);masks[name]=m
    labels,n=ndimage.label(m,np.ones((3,3),bool));sizes=np.bincount(labels.ravel())[1:]
    dist=ndimage.distance_transform_cdt(m,metric='chessboard');maxrad=max(0,int(dist.max())-1)
    windows=[]
    for length,stride in MW_WINDOWS:
        radius=int(round(length/spacing))//2;step=int(round(stride/spacing))
        complete=_inner(m,radius);sample=np.zeros_like(m);sample[::step,::step]=True
        selected=complete&sample;masks[f'{name}_window_{int(length)}m']=selected
        windows.append(dict(length_m=length,stride_m=stride,contributing_width_cells=2*radius+1,
            complete_centres_all_phases=int(complete.sum()),registered_centres=int(selected.sum())))
    seg={str(int(lag)):dict(x=int(_span_mask(m,int(lag/spacing),1).sum()),y=int(_span_mask(m,int(lag/spacing),0).sum())) for lag in HURST_LAGS_M}
    rows.append(dict(name=name,cells=int(m.sum()),area_km2=int(m.sum())/400,components_8_connected=int(n),
        largest_component_km2=0 if not n else int(sizes.max())/400,max_complete_square_radius_cells=maxrad,
        max_complete_square_span_m=2*maxrad*spacing,full_gradient_centres=int(_inner(m,1).sum()),
        windows=windows,complete_segment_pairs=seg,qualified=False))
np.savez_compressed(a.out/'SUPPORT_MASKS.npz',**masks)
out=dict(status='UNQUALIFIED_SUPPORT_OPPORTUNITY_DIAGNOSTIC',source_report_sha256=sha(R/c['source_report']),
 mapping_masks_sha256=sha(p),fan_table_sha256=sha(R/c['fan_table']),support_masks_sha256=sha(a.out/'SUPPORT_MASKS.npz'),
 manifest_sha256=sha(a.manifest),rows=rows,qualified_examples=0,descriptor_values_measured=False,
 target_records=[by_id[i] for i in c['fan_ids']],
 shared_modules=[dict(path=str((R/'ChatGPT/world_model'/name).relative_to(R)).replace('\\','/'),sha256=sha(R/'ChatGPT/world_model'/name)) for name in ('district_descriptors.py','reference_use.py')],
 limits=['Masks are unqualified candidates: these counts are opportunities, not eligible observations.',
 'The all-fan union may mix separate mapped fan units; per-object rows keep the three target identities separate.',
 'Largest connected component is not a complete window, a fan or an independent regional example.',
 'This does not map apex/toe or validate the proposed radial index; no slopes, relief targets or calibrated weights are produced.'])
(a.out/'REPORT.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
