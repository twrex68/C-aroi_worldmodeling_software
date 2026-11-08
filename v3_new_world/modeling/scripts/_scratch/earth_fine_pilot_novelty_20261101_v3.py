"""Independent saved-pilot detail/repetition diagnostics; no shaping.
REUSE CHECK: inspector12 datum-removed repeated-neighbourhood correlation;
branch readback v3 source-gradient comparisons; F53 exact source ownership.
Use actual output arrays, never transform IDs as proof of novel morphology.
No correlation cutoff is introduced and no final visual approval is inferred.
"""
import argparse,hashlib,json,os,time
from pathlib import Path
import numpy as np
import cearoi_s12_sheet_geom_v3 as G
import cearoi_metric_v1 as M
ap=argparse.ArgumentParser()
for k in ('profile','generation','out'):ap.add_argument('--'+k,required=True)
ap.add_argument('--comparison');a=ap.parse_args();cfg=json.loads(Path(a.profile).read_text(encoding='utf-8'));generation=Path(a.generation);out=Path(a.out);out.mkdir();started=time.perf_counter()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
report=json.loads((generation/'report.json').read_text());assert sha(generation/'terrain_75m.npz')==report['payload_sha256']
with np.load(generation/'terrain_75m.npz') as d:z=d['height_m'];free=d['editable']
with np.load(cfg['source']) as d:base=d['baseline_m']
current=Path(cfg['assembly']).parents[1];plan=json.loads((current/'placement/PLACEMENT.json').read_text());assert sha(current/'placement/placement.npz')==plan['payload_sha256']
with np.load(current/'placement/placement.npz') as d:owner=d['node_owner'];chosen=d['chosen_templates'];places=d['placements']
with np.load(cfg['assembly']) as d:desired_x=d['east_difference_m']-np.diff(base,axis=1);desired_y=d['south_difference_m']-np.diff(base,axis=0)
q=json.loads(Path(cfg['qualification']).read_text());geom=G.sheet_geom('lp',frame=q['frame']);h,w=z.shape;lat,_=geom.latlon(np.arange(h,dtype=float),np.zeros(h));dx=1000*M.ew_km_per_deg(lat)*q['frame']['dlon_deg'];dy=1000*M.KM_PER_DEG*q['frame']['dlat_deg']
bank_of_unit=np.r_[-1,[plan['templates'][int(t)]['bank_index'] for t in chosen]];totals=np.zeros((6,6),float)
for left,right,src,actual,length,bed in ((owner[:,:-1],owner[:,1:],desired_x,np.diff(z,axis=1),dx[:,None],np.diff(base,axis=1)),(owner[:-1],owner[1:],desired_y,np.diff(z,axis=0),dy,np.diff(base,axis=0))):
 mask=(left>0)&(left==right);bank=bank_of_unit[left[mask]];slope_s=src[mask]/75.;slope_t=(actual/length)[mask];increment=((actual-bed)/length)[mask]
 for i in range(6):
  take=bank==i;totals[i]+=np.array([int(take.sum()),np.sum(slope_s[take]**2),np.sum(slope_t[take]**2),np.sum((slope_t[take]-slope_s[take])**2),np.sum(increment[take]**2),np.sum((increment[take]-slope_s[take])**2)])
ev=Path(cfg['evidence_root']);bindings=json.loads((ev/'branch_profile_20261101/composition/SOURCE_BINDINGS.json').read_text());gradient=[]
for i,ref in enumerate(bindings['references']):
 n,ss,tt,ee,ii,ie=totals[i];assert n>0
 gradient.append(dict(id=ref['id'],complete_unit_cardinal_edges=int(n),source_slope_rms=float(np.sqrt(ss/n)),output_slope_rms=float(np.sqrt(tt/n)),slope_error_rms=float(np.sqrt(ee/n)),output_to_source_rms=float(np.sqrt(tt/ss)),output_minus_bed_slope_rms=float(np.sqrt(ii/n)),increment_to_source_rms=float(np.sqrt(ii/ss)),increment_error_rms=float(np.sqrt(ie/n))))
groups={}
for i,tid in enumerate(chosen):
 t=plan['templates'][int(tid)];groups.setdefault((t['bank_index'],t['source_label']),[]).append(i)
rotations=[np.array(m,int) for m in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))];sy,sx=np.indices((70,70));source_points=np.stack((sy,sx),axis=-1)
pairs=[];source_comparisons=[];sample_counts={};excluded=0
with np.load(ev/'earth_sampling_20261101/sampled_sources.npz') as samples:
 for (bi,label),indices in sorted(groups.items()):
  # Fixed source-use order, not selection by a desirable correlation.
  candidates=sorted(set(indices[j] for j in (0,len(indices)//2,len(indices)-1)));views=[]
  for i in candidates:
   t=plan['templates'][int(chosen[i])];rot=rotations[t['quarter_turn']];ay,ax=divmod(int(places[i,0]),w);shift=np.array([ay,ax])-np.array(t['source_outlet_yx'])@rot.T
   pos=source_points@rot.T+shift;y,x=pos[...,0],pos[...,1]
   if y.min()<0 or x.min()<0 or y.max()>=h or x.max()>=w or not free[y,x].all():excluded+=1;continue
   terrain=z[y,x];values=terrain-terrain.mean();bounds=[int(y.min()),int(y.max()),int(x.min()),int(x.max())];views.append((i,values,bounds))
   source=samples[t['reference_id']+'_original_mean'];source=source-source.mean();den=float(np.sqrt(np.sum(source**2)*np.sum(values**2)))
   source_comparisons.append(dict(unit=i+1,id=t['reference_id'],source_label=int(label),correlation=float(np.sum(source*values)/den) if den else None,datum_removed_difference_rms_m=float(np.sqrt(np.mean((source-values)**2))),output_relief_rms_m=float(np.sqrt(np.mean(values**2)))))
  sample_counts[str(bi)+':'+str(label)]=len(views)
  for j,(i,x,bx) in enumerate(views):
   for k,y,by in views[j+1:]:
    if not (bx[1]<by[0] or by[1]<bx[0] or bx[3]<by[2] or by[3]<bx[2]):continue
    den=float(np.sqrt(np.sum(x*x)*np.sum(y*y)))
    pairs.append(dict(first=i+1,second=k+1,reference_id=plan['templates'][int(chosen[i])]['reference_id'],source_label=int(label),correlation=float(np.sum(x*y)/den) if den else None,difference_rms_m=float(np.sqrt(np.mean((x-y)**2))),maximum_difference_m=float(np.max(abs(x-y))),exact_datum_removed_match=bool(np.array_equal(x,y))))
assert pairs and source_comparisons
def percentiles(rows,key):
 v=[r[key] for r in rows if r[key] is not None];return dict(zip(('min','p50','p90','p95','p99','max'),map(float,np.percentile(v,[0,50,90,95,99,100]))))
matched=json.loads((Path(a.comparison) if a.comparison else generation/'comparison/READBACK.json').read_text(encoding='utf-8')); assert matched['terrain_sha256']==report['payload_sha256']
result=dict(status='SAVED_DETAIL_AND_REPETITION_DIAGNOSTICS_NOT_VISUAL_APPROVAL',terrain_sha256=report['payload_sha256'],placement_sha256=plan['payload_sha256'],script_sha256=sha(__file__),source_gradient_comparisons=gradient,
 repeated_neighbourhood_pair_count=len(pairs),neighbourhood_sampling='First/middle/last unit in saved placement order per source feature; canonical source orientation; full 70x70 footprint editable; disjoint target boxes only.',excluded_footprints=excluded,feature_sample_counts=sample_counts,pair_correlation_percentiles=percentiles(pairs,'correlation'),source_to_output_correlation_percentiles=percentiles(source_comparisons,'correlation'),exact_neighbourhood_matches=sum(p['exact_datum_removed_match'] for p in pairs),worst_pairs=sorted(pairs,key=lambda p:p['correlation'] if p['correlation'] is not None else -2,reverse=True)[:12],pairs=pairs,source_comparisons=source_comparisons,matched_physical_comparisons=matched['comparisons'],seconds=time.perf_counter()-started,
 limitations=['A finite neighbourhood sample is not an exhaustive world-wide no-copy proof.','Constituent source branches intentionally inspire morphology; whole-neighbourhood resemblance and cross-region repetitions require visual assessment.','Gradient retention and correlation are diagnostics, not invented acceptance cutoffs. Both full-terrain slopes and increments above the inherited regional bed are reported; the bed must not be mistaken for seeded detail.','Canonical source-orientation repetitions use the retained target indices; E-W spacing varies within the qualified 73.6–75 m bounds. Matched fidelity views use exact metric-aware cell integration.'])
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps({k:result[k] for k in ('status','source_gradient_comparisons','repeated_neighbourhood_pair_count','pair_correlation_percentiles','source_to_output_correlation_percentiles','exact_neighbourhood_matches','seconds')}),flush=True)
