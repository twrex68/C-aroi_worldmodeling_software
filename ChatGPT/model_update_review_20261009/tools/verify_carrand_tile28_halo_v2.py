"""Independently compare all halo fields and the final growth mask."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from check_carrand_combined_carry_seams_v1 import Carry, exact


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    saved = load_json(bound(cfg['inputs']['halo_context']))
    assert saved['passed'] and saved['native_bbox'] == [3300, 3664, 4385, 4855]
    box = saved['native_bbox']
    current, counts = Carry(cfg).query(box)
    domain = load_json(bound(cfg['inputs']['final_domain_control']))
    assert domain['passed']
    checks = {}
    with np.load(bound(saved['payload']), allow_pickle=False) as archive:
        mask_keys = {'native_bbox', 'final_domain', 'pass_released',
                     'pass_crest', 'pass_held_spur_rim', 'saral_fixed'}
        fields = set(archive.files)-mask_keys
        checks['all_sixty_source_fields'] = len(fields) == len(current) == 60 and fields == set(current)
        for key in sorted(fields):
            checks[key] = exact(archive[key], current[key])
        with np.load(bound(domain['payload']), allow_pickle=False) as full:
            for key in sorted(mask_keys-{'native_bbox'}):
                checks[key] = exact(archive[key], full[key][box[0]:box[1],box[2]:box[3]])
        own = archive['final_domain']
        released = archive['pass_released']
        checks['only_pass_release_reopens_protection'] = not (
            own & current['driver_protect'] & ~released).any()
        checks['pass_edits_outside_transient_upland'] = not any(
            (current['upl_type'] > 0)[archive[key]].any()
            for key in ('pass_released','pass_crest','pass_held_spur_rim'))
    assert all(checks.values()), {key:value for key,value in checks.items() if not value}
    control = report.parent / 'CARRAND_TILE28_HALO_VERIFIED_v2.json'
    write_new_json(control, dict(passed=True, inputs=cfg['inputs'], native_bbox=box,
                                 source_fields_exact=len(fields), checks=checks,
                                 current_carry_counts=counts,
                                 numerical_preparation_complete=False,
                                 scope='Independent sixty-field halo/current-carry and final-domain equality; no erosion or fit.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=control.relative_to(ROOT).as_posix(),
                                             **file_identity(control))))
