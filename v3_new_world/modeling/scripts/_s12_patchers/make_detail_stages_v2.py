"""Extend the saved-sample diagnosis with full-sheet pilot change attribution."""
import ast,hashlib,os
from pathlib import Path
def main():
 here=Path(__file__).resolve().parents[1];p=here/'_scratch/downstream_detail_stages_20261031.py'
 assert hashlib.sha256(p.read_bytes()).hexdigest()=='5ba75c2aebd5c2db88f451adf05a7f39373deb1f47e240a14b76afc18db8a7a4'
 body=p.read_text(encoding='utf8');anchor="with (out/'READBACK.json').open('x',encoding='utf8') as f:"
 addition='''if '--baseline' in sys.argv:
 import l3_plains_stage_v14 as F
 import l3_seam_grade_v15 as S
 baseline=Path(sys.argv[sys.argv.index('--baseline')+1]);z0=np.load(baseline/'lp_elev_v17.npy',mmap_mode='r');z1=np.load(generation/'lp_elev_v17.npy',mmap_mode='r')
 with np.load(rf/rep['inputs']['field']/'lp_uplift_field.npz') as f:cls=f['source_cls'];protect=f['protect']
 district=F.blocks_to_px(F.DL.load_districts('lp',purpose='terrain')['district'].astype(np.uint8),*cls.shape)
 target=(cls==12)&(district==6);changed=z0!=z1;delta=np.asarray(z1-z0)
 counts=lambda m:{str(int(k)):int(v) for k,v in zip(*np.unique(cls[m],return_counts=True))}
 change=dict(total_cells=int(changed.sum()),in_parameter_class_district=int((changed&target).sum()),outside_parameter_class_district=int((changed&~target).sum()),changed_by_class=counts(changed),outside_by_class=counts(changed&~target),source_protected_changed=int((changed&protect).sum()),delta_percentiles_m=np.percentile(delta[changed],[0,1,50,99,100]).tolist() if changed.any() else [])
 change['outside_delta_percentiles_m']=np.percentile(delta[changed&~target],[0,1,50,99,100]).tolist() if (changed&~target).any() else []
 change['crop_basin_screens']=[]
 for spec in rep['detail_samples']['spec']:
  y0,x0,y1,x1=spec['bbox'];ss=np.s_[y0:y1,x0:x1];before=np.asarray(z0[ss],float);after=np.asarray(z1[ss],float);water=samples[spec['name']+'__water'];seeds=water.copy();seeds[[0,-1]]=True;seeds[:,[0,-1]]=True
  labels,new,filled,dep=S._new_basins(before,after,seeds);rows=[]
  for label in new:
   m=labels==label
   if m.sum()<S.FILL_MIN_CELLS:continue
   rows.append(dict(cells=int(m.sum()),max_depth_m=float((filled-after)[m].max()),touches_edge=bool(m[[0,-1]].any() or m[:,[0,-1]].any())))
  change['crop_basin_screens'].append(dict(sample=spec['name'],new_basins=rows,limitation='Crop boundary screen; not full-catchment hydraulic certification'))
 result['pilot_vs_baseline']=change
 result['baseline_height_sha256']=hashlib.sha256((baseline/'lp_elev_v17.npy').read_bytes()).hexdigest()
'''
 assert body.count(anchor)==1;body=body.replace(anchor,addition+anchor,1);ast.parse(body)
 out=here/'_scratch/downstream_detail_stages_20261031_v2.py';assert not out.exists()
 with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
