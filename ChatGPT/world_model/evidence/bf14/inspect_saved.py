"""Read-only signed-gradient and control summary for an analytical fixture."""
import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for key in ('root','work','out'):p.add_argument('--'+key,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
try:
    import numpy as np
    import cearoi_metric_v1 as metric
    audit_path=a.root/'ChatGPT/world_model/evidence/ia14/audit_r1/out/VERIFY.json'
    audit=read(audit_path);assert audit['passed']
    blob=a.root/audit['candidate_blob_path'];assert sha(blob)==audit['candidate_blob_sha256']
    with np.load(blob,allow_pickle=False) as fields:
        z=fields['baseline_m'];mask=fields['measurement_mask'];authored=fields['authored_fixed'];context=fields['context_fixed'];ports=fields['outlets']
    h,w=z.shape;assert z.size==audit['cells'] and int((authored|context).sum())==audit['fixed_cells']
    frame=audit['profile']['metric_frame'];rows=np.arange(h)
    north_m=frame['dlat_deg']*metric.KM_PER_DEG*1000.
    east_m=frame['dlon_deg']*metric.KM_PER_DEG*1000.*np.cos(np.radians(frame['lat_n']-(rows+.5)*frame['dlat_deg']))
    support=mask[1:-1,1:-1]&mask[:-2,1:-1]&mask[2:,1:-1]&mask[1:-1,:-2]&mask[1:-1,2:]
    dy=(z[2:,1:-1].astype(float)-z[:-2,1:-1])/(2*north_m)
    dx=(z[1:-1,2:].astype(float)-z[1:-1,:-2])/(2*east_m[1:-1,None])
    q=[0,.1,.25,.5,.75,.9,1]
    stats={name:dict(zip(map(str,q),map(float,np.quantile(values[support],q)))) for name,values in [('south_gradient',dy),('east_gradient',dx)]}
    slope=np.degrees(np.arctan(np.hypot(dy[support],dx[support])))
    anchors=np.argwhere(authored & ~context)
    anchor_rows=[dict(y=int(y),x=int(x),fraction_y=float(y/(h-1)),fraction_x=float(x/(w-1)),height_m=float(z[y,x])) for y,x in anchors] if len(anchors)<=100 else []
    bounds=np.argwhere(~context)
    summary=dict(passed=True,source_audit_sha256=sha(audit_path),source_blob_sha256=sha(blob),
        source_shape=list(z.shape),complete_gradient_cells=int(support.sum()),physical_steps_m=dict(north=north_m,east_range=[float(east_m.min()),float(east_m.max())]),
        gradient_quantiles=stats,baseline_slope_quantiles=dict(zip(map(str,q),map(float,np.quantile(slope,q)))),
        authored_cells=int(authored.sum()),context_cells=int(context.sum()),interior_authored_cells=len(anchors),interior_authored=anchor_rows,
        non_context_bounds_yx=[bounds.min(axis=0).tolist(),bounds.max(axis=0).tolist()],receiving_ports=int(ports.sum()),
        source_anchor_height_m=audit['anchor_height_m'],reference_ranges=audit['reference_ranges'],
        source_initial_metrics=audit['measurements']['initial'],source_final_metrics=audit['measurements']['final'],
        scientific_acceptance=False,real_terrain_generated=False)
    (a.out/'SUMMARY.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
