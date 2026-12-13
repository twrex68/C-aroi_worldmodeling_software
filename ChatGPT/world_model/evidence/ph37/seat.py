"""Carry stamp 133's source peak and cap up with the registered LP-1 bed rise under R151."""

import os
from pathlib import Path

from world_model.evidence.wa33.common import dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE = Path(__file__).resolve().parent
R135_CAP_M = 8424.


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    geo_path=HERE/'bind_r1/out/SURVEY.json'
    datum_path=HERE/'datum_r1/out/DATUM.json'
    geo=load_json(geo_path);datum=load_json(datum_path)
    declared.require_inside('lp',geo['bbox'],root=root)
    source=geo['control']
    assert datum['peak']==source and source['stamp']==133 and source['tier']=='large'
    old_top=float(source['peak_target_m']); old_bed=float(source['regional_base_m']); old_cap=float(source['cap_m'])
    new_bed=float(datum['lp1_base_near_peak_m'])
    bed_raise=new_bed-old_bed
    assert bed_raise>0 and old_bed<old_top<=old_cap
    new_cap=min(R135_CAP_M,old_cap+bed_raise)
    new_top=min(new_cap,old_top+bed_raise)
    assert new_top>new_bed and abs((new_top-new_bed)-(old_top-old_bed))<1.e-9
    write(args.out/'R151_CORRECTION.json',dict(status='PASS',authorities=['R22','R102-1','R151 29 October clarification','R135'],
          location_yx=source['peak_yx'],source=dict(peak_m=old_top, local_bed_m=old_bed, tier_cap_m=old_cap),
          effective=dict(peak_m=new_top, local_bed_m=new_bed, tier_cap_m=new_cap),
          lift_m=bed_raise,source_relief_preserved_m=old_top-old_bed, planetary_cap_m=R135_CAP_M,
          historic_original_record_m=3861.8, r102_envelope_uses_source_summit_before_lift=True,
          geography=file_identity(geo_path),datum=file_identity(datum_path),
          supersedes_unshifted_production_target=True, unchanged_legacy_semantic_key='d3bbc830331c'))


if __name__=='__main__':
    dispatch(main)
