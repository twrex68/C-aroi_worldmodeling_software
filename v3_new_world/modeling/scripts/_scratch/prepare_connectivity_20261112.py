"""Bind one declared repair to the same controls, seed and source descriptors."""
import argparse,hashlib,json
from pathlib import Path
from world_model.district_carver import PRECISION_CODE_PATHS,condition_targets
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();a.out.mkdir()
p=read(B/'dcp12/prepare_r2/out/PROFILE.json')
targets,_=condition_targets(read(R/p['inputs']['measurements']['path']),p['seed'])
p.update(schema='district-carver-component-v2',generation_id='manufactured-a1-connectivity-20261112-r6',
    code={rel:sha(R/rel) for rel in PRECISION_CODE_PATHS},
    connectivity=dict(method='retained_precision_breach',max_cut_m=2*targets['relief_1km_mw_m'],max_breach_m=4000.,
        minimum_grade=.005,valley_slope_deg=targets['slope_p50_deg']))
(a.out/'PROFILE.json').write_text(json.dumps(p,indent=2)+'\n',encoding='utf-8')
(a.out/'RATIONALE.json').write_text(json.dumps(dict(same_seed=True,same_input_identities=True,
    max_cut='Twice the drawn 1 km relief, a declared geometric safety limit, not local source error.',
    max_breach='4 km, the existing initialization scale, not a qualified complete-catchment measurement.',
    minimum_grade='Legacy parameter name now supplies the requested grade ceiling, 0.005 m/m; endpoint-adaptive traces use at most half the available endpoint drop per path length, above the retained float32 resolution floor.',
    valley_width='Existing dissection cross-section using the drawn median hillslope angle.',
    initialization='Preserve positive desired perturbations and apply the existing smooth exponential bound locally to negative excursions, reserving the same incision headroom.',fill='Zero. Unresolved raw pits remain failures.',scientific_acceptance=False),indent=2)+'\n',encoding='utf-8')
