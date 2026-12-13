"""Measure failed construction hypotheses and save a bounded diagnosis."""
import json
from pathlib import Path
import numpy as np
from scipy.signal import find_peaks
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from world_model.evidence.wa33.common import dispatch


def main(a):
    assert declared.record()['declaration']['no_world_region']
    base=Path('F:/LP-terrain/ChatGPT/world_model/evidence/qr91')
    rows=[]
    for run in ('specimens_r1','specimens_r2'):
        for family in ('canyon_mesa','sharp_alpine','hill_plain'):
            for size in (257,513):
                source=base/run/'out'/f'{family}-{size}.npz'
                with np.load(source) as d:
                    z=d['height'];initial=d['initial'];pre=d['pre_overprint'];area=d['area_m2']
                gy,gx=np.gradient(z,50.)
                slope=np.degrees(np.arctan(np.hypot(gx,gy)))
                spacings=[];counts=[]
                for fraction in (.25,.35,.65,.75):
                    profile=z[:,int((size-1)*fraction)]
                    peaks,_=find_peaks(profile,prominence=5.,distance=2)
                    counts.append(len(peaks))
                    spacings.extend((50.*np.diff(peaks)).tolist())
                rows.append(dict(run=run,family=family,size=size,
                    elevation_source=dict(path=str(source),**file_identity(source)),
                    slope_p50_p90_p99_degrees=np.percentile(slope,[50,90,99]).tolist(),
                    slope_over_60_share=float(np.mean(slope>60.)),
                    initial_to_evolved_max_change_m=float(np.max(np.abs(pre-initial))),
                    overprint_max_cut_m=float(np.max(pre-z)),
                    interior_area_lt_1ha_share=float(np.mean(area[1:-1,1:-1]<10000.)),
                    interior_area_lt_1km2_share=float(np.mean(area[1:-1,1:-1]<1e6)),
                    north_south_profile_peak_counts=counts,
                    diagnostic_peak_spacing_m=np.percentile(spacings,[10,50,90]).tolist() if spacings else None,
                    morphology_state='internally_rejected',production_allowed=False))
    decision=dict(status='BOTH_ANALYTICAL_CONSTRUCTION_HYPOTHESES_INTERNALLY_REJECTED',
        no_more_variants_before_diagnosis=True,rows=rows,
        observed=['Both implementations retain repeated, near-parallel small channels and lack an appropriate hierarchy of broad valleys, minor gullies and divides.',
                  'The mesh reduces alignment to the delivery lattice but does not supply a physical valley hierarchy. Its success on a rotation fixture is not a terrain pass.',
                  'The plateau macroform preserves a cap but largely stalls at a thin outer edge. It does not produce the required interior canyons, remnants and bench relationships.',
                  'Trough envelopes remove nearest-stage selection jumps as a calculation, but incomplete area-threshold channel seeds still create abrupt local cuts.'],
        mechanism_hypotheses=['Uniform runoff and stream-power incision active at almost every cell let initial microscale irregularity organize rills before a terrain-family valley hierarchy exists.',
                             'Weak short-range transport and a smooth initial massif do not supply explicit ridge, saddle, headwall, scarp and depositional-floor geometry.',
                             'A binary area threshold on a sampled distributed flow field is not a continuous glacial trough network.'],
        next_implementation='Construct explicit, multiscale, terrain-specific ridge/valley or cap/scarp/bench geometry first, using locally qualified relative sections for cross-profile roles. Reuse erosion only as a bounded overprint. Do not repeat another global incision variant.',
        useful_retained_tools=['Exact provenance bridge','Rejected terrain reuse checks','Analytical conservation and restart fixtures','Mesh bearing-invariance fixture','Continuous lower-envelope calculation'],
        scientific_rate_calibration=False,author_review_requested=False,terrain_decisions_needed=[])
    (a.out/'DIAGNOSIS.json').write_text(json.dumps(decision,indent=2)+'\n',encoding='utf-8')
    print('Failed hypotheses measured and diagnosed. No specimen is eligible for propagation or author quality review.')


if __name__=='__main__':dispatch(main)
