"""Read-only resolution assessment on all six approved source selections.
REUSE CHECK: anchors v8 physical average sampler, existing eligibility/source
receipts, F5 v4 band definitions. No terrain, new reference, image or fit.
"""
import os,json,hashlib,time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import c1_dem_anchors_v8 as A
# Reuse only the unchanged pure-numpy/scipy metric function. The GIS environment
# lacks numba, used by unrelated routing functions in the same module.
import ast,types
metric_path=Path(A.__file__).with_name('cearoi_f5_metrics_v4.py')
metric_ast=ast.parse(metric_path.read_text(encoding='utf-8'))
metric_function=next(node for node in metric_ast.body if isinstance(node,ast.FunctionDef) and node.name=='band_rms')
metric_scope={'np':np,'ndimage':nd}
exec(compile(ast.Module(body=[metric_function],type_ignores=[]),str(metric_path),'exec'),metric_scope)
M=types.SimpleNamespace(band_rms=metric_scope['band_rms'])
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'resolution_assessment_20261101_r4';out.mkdir();started=time.perf_counter()
read=lambda p:json.loads(p.read_text(encoding='utf-8'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
refs=read(ev/'source_eligibility_20261031/INSPECTION.json')['references'];records=[]
bands=((.15,.3),(.3,.6),(.6,1.2));arrays={}
for ref in refs:
 spec=ref['spec'];views=read(Path(spec['views'])/'READBACK.json')
 source=next(v['source'] for v in views['views'] if v['key']==spec['key'])
 z,geo=A.source_grid(source,18.,.0125,{})
 n=z.shape[0];assert z.shape==(1440,1440)
 yy,xx=np.indices(z.shape);east=-9000+(xx+.5)*12.5;north=9000-(yy+.5)*12.5
 e0,n0,e1,n1=np.array(spec['include_boxes_km'][0])*1000
 selected=(east>=e0)&(east<e1)&(north>=n0)&(north<n1)
 core=(east>=e0+1200)&(east<e1-1200)&(north>=n0+1200)&(north<n1-1200)
 assert core.any() and not spec['exclude_boxes_km']
 # All diagnostics have a 1.2-km inset, so only the approved 6-km selection
 # is required for the full filter stencil. Crop before repeated filtering.
 ys,xs=np.nonzero(selected);window=np.s_[ys.min():ys.max()+1,xs.min():xs.max()+1]
 z=z[window];core=core[window];selected=selected[window];n=z.shape[0]
 assert z.shape==(480,480)
 yy,xx=np.indices(z.shape)
 baseline=M.band_rms(z,.0125,bands,core);results=[]
 ys,xs=np.nonzero(selected);sl=np.s_[ys.min():ys.max()+1,xs.min():xs.max()+1]
 arrays[spec['id']+'_12p5']=z[sl].astype('float32')
 for step in (25,50,75,100):
  k=int(step/12.5);coarse=z.reshape(n//k,k,n//k,k).mean(axis=(1,3))
  # Equal-area block means of the same projected fine grid; reconstruct only
  # for common-support diagnostics. This is not invented fine terrain.
  back=nd.map_coordinates(coarse,[(yy+.5)/k-.5,(xx+.5)/k-.5],order=1,mode='nearest',prefilter=False)
  metrics=M.band_rms(back,.0125,bands,core)
  delta=(back-z)[core];results.append(dict(step_m=step,height_rmse_m=float(np.sqrt(np.mean(delta**2))),height_absolute_error_p95_m=float(np.percentile(abs(delta),95)),bands={f'{lo}-{hi}km':dict(fine_std_m=baseline[f'{lo}-{hi}km'],reconstructed_std_m=metrics[f'{lo}-{hi}km'],ratio=metrics[f'{lo}-{hi}km']/baseline[f'{lo}-{hi}km'],samples_across_lower_band=lo*1000/step) for lo,hi in bands}))
  arrays[spec['id']+'_'+str(step)+'_reconstruction']=back[sl].astype('float32')
 record=dict(id=spec['id'],native_steps_m=[s['native_sample_steps_m'] for s in geo['source_members']],source_archive_sha256=source['sha256'],source_datum=geo['native_vertical_datum'],geometry_steps_m=geo['actual_cardinal_steps_m'],approved_box_m=[int(v) for v in (e0,n0,e1,n1)],comparison_core_km2=float(core.sum()*12.5**2/1e6),results=results)
 records.append(record)
 with (out/(spec['id']+'.json')).open('x',encoding='utf-8') as f:json.dump(record,f,indent=2);f.flush();os.fsync(f.fileno())
 print(spec['id'],[(r['step_m'],round(r['height_rmse_m'],3)) for r in results],flush=True)
 del z,back,coarse,yy,xx,east,north
with (out/'samples.npz').open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
result=dict(status='RESOLUTION_ASSESSMENT_NOT_TERRAIN_OR_RESOLUTION_APPROVAL',references=records,seconds=time.perf_counter()-started,samples_sha256=sha(out/'samples.npz'),script_sha256=sha(Path(__file__)),sampler_sha256=sha(Path(A.__file__)),method='Native GIS -> existing 12.5m physical average warp -> exact aligned block means at 25/50/75/100m -> bilinear reconstruction solely for identical-support F5 statistics. 1.2km inset inside each approved 6km selection.',limitations=['The 12.5m baseline is itself sampled, not a claim of native vertical accuracy or perfect terrain.','Reconstruction/filter choices affect ratios; diagnostics are not morphology acceptance.','No channel-head, drainage or complete-catchment preservation certification.','No generated terrain, placement, fitting or visual decision.','Only rolling-plains references assessed; other terrain subclasses require separate scale assessment.'])
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print('COMPLETE',result['seconds'],flush=True)
