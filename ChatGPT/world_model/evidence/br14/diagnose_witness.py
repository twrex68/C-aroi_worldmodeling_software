"""Read-only attribution of the inspected artifact, no new terrain or image.

REUSE CHECK: the stored requested delta and witness arrays already contain the
needed before/after information. Reconstruct that same request, not a new
seed or candidate. Extend the retained direct-neighbor directional diagnostic.
"""
import argparse,hashlib,json,math
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
import numpy as np
D=Path(__file__).parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
entry=read(D/'candidate_r1/out/journal/commit-000001.json');blob=D/'candidate_r1/out/journal'/entry['blob']['path']
assert hashlib.sha256(blob.read_bytes()).hexdigest()==entry['blob']['sha256']
with np.load(blob) as f:v={k:f[k] for k in f.files}
f=read(D/'candidate_r1/out/REPORT.json')['profile']['metric_frame'];H,W=v['height_m'].shape
r=v['witness_receiver'].ravel();edge=r>=0;ids=np.flatnonzero(edge);parent=r[edge]
dy=ids//W-parent//W;dx=ids%W-parent%W
mask=v['measurement_mask'].ravel()[edge];drops=v['witness_drop_m'].ravel()[edge]
request=v['baseline_m'].astype(float)+v['requested_initial_delta_m']
initial=v['initial_m'];final=v['height_m']
requests=request.ravel()[edge]-request.ravel()[parent]
stats={}
for name,z in [('initial',initial),('final',final)]:
    fall=z.ravel()[edge].astype(float)-z.ravel()[parent]
    # Inward rounding permits at most one child float32 ULP above the exact
    # imposed edge floor; this identifies binding numerical constraints.
    ulp=np.spacing(np.maximum(abs(z.ravel()[edge]),abs(z.ravel()[parent]))).astype(float)
    active=(fall-drops)<=ulp*1.01
    stats[name]=dict(binding_edges=int(active.sum()),binding_measurement_edges=int((active&mask).sum()),
        measurement_edges=int(mask.sum()),binding_measurement_fraction=float(np.mean(active[mask])),
        binding_east_west_fraction=float(np.mean(dy[active&mask]==0)))
perturb=initial.astype(float)-v['baseline_m']
report=dict(passed=True,candidate_blob_sha256=entry['blob']['sha256'],new_terrain_attempts=0,new_layouts=0,
    measurement_witness_edges=int(mask.sum()),east_west_measurement_witness_fraction=float(np.mean(dy[mask]==0)),
    requested_initial_violations=int(np.sum(requests<drops)),
    requested_initial_measurement_violations=int(np.sum((requests<drops)&mask)),
    selected_initial_changed_request_cells=int(np.count_nonzero(abs(perturb-v['requested_initial_delta_m'])>np.spacing(abs(initial)))),
    phases=stats,
    conclusion='The chosen baseline witness is a sufficient construction certificate, not authored geography. Its compulsory east-west edges overconstrain both initialization and dissection; the saved plate shows the resulting stepped channels. Retain the interval/cut proof but do not promote this fixed-witness recipe.',
    next_mechanism='Prove a bounds-aware choice of receiving forest from requested terrain using existing priority-flood/path-cost kernels, with fixed-cell upper limits and explicit physical drops. Test on temporary branching fixtures before any production edit or new saved candidate.',
    limitations=['This single manufactured basin is not a general terrain-quality benchmark.',
        'Prior and current charts differ; cross-version metrics alone do not isolate causation.',
        'No replacement forest, height field or terrain candidate is constructed by this diagnostic.'],
    scientific_acceptance=False)
(a.out/'DIAGNOSIS.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
