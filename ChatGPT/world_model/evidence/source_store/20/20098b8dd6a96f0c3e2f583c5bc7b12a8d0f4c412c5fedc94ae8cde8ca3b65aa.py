"""Bind the nine new post-v101 Carrand arrays for streaming retention audit."""
import datetime

from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


STEM = 'carrand_data_preservation_v102'
CONTROLS = (
    'carrand_complete_owned_native_v1.work/CARRAND_OWNED_NATIVE_RAW_v1.json',
    'carrand_fit_prefit_support_v1.work/CARRAND_FIT_PREFIT_SUPPORT_v1.json',
    'carrand_fit_raw_support_v1.work/CARRAND_FIT_RAW_SUPPORT_v1.json',
    'carrand_owned_prefit_zs_ceil_v1.work/CARRAND_OWNED_PREFIT_ZS_CEIL_v1.json',
    'carrand_principal_region_004_return_v1.work/CARRAND_LARGE_NATIVE_RETURN_v1.json',
    'carrand_principal_region_012_return_v1.work/CARRAND_LARGE_NATIVE_RETURN_v1.json',
    'carrand_principal_region_121_return_v1.work/CARRAND_LARGE_NATIVE_RETURN_v1.json',
    'carrand_principal_region_143_return_v1.work/CARRAND_LARGE_NATIVE_RETURN_v1.json',
    'carrand_unowned_prefit_zs_ceil_v1.work/CARRAND_UNOWNED_PREFIT_ZS_CEIL_v1.json',
)


def main():
    prior_ref = ref(E + 'carrand_data_preservation_v101.json')
    prior = read(prior_ref['path'])
    assert prior['passed'] and not prior['failures']
    old = {row['path'] for row in prior['assets']}
    evidence = ROOT / E
    current = {path.relative_to(ROOT).as_posix() for path in evidence.rglob('*')
               if path.is_file() and path.suffix.lower() in
               ('.npy', '.npz', '.bin', '.png', '.jpg', '.jpeg')}
    new = current - old
    controls = []
    bound_assets = set()
    for path in CONTROLS:
        reference = ref(E + path)
        control = read(reference['path'])
        assert control['passed'] and control['payload']['path'] in new
        assert ref(control['payload']['path']) == control['payload']
        bound_assets.add(control['payload']['path'])
        controls.append(reference)
    assert len(new) == len(bound_assets) == 9 and new == bound_assets
    inventory_path = E + STEM + '_inventory.json'
    save(inventory_path, dict(schema='carrand-post-v101-preservation-inventory-v102',
        written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        files=controls, count=len(controls), new_assets=sorted(new),
        prior_catalogue=prior_ref,
        scope='Exactly nine new versioned Carrand arrays since catalogue101; producer controls bind every byte.'))
    base = read(P + 'carrand_v7_terminal_preservation_v101.json')
    receipt, receipt_ref = passed('carrand_fit_prefit_support_verified_v1')
    proof_ref = receipt['result']['control']
    assert read(proof_ref['path'])['complete_sparse_prefit_support_verified']
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    sources[T + 'prepare_carrand_data_preservation_v102.py'] = ref(
        T + 'prepare_carrand_data_preservation_v102.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + STEM + '_dependencies.json', deps)
    base['catalogue_version'] = 102
    base['inputs']['preservation'] = prior_ref
    base['inputs']['metadata_inventory'] = ref(inventory_path)
    base['inputs']['provenance_dependencies'] = ref(P + STEM + '_dependencies.json')
    base['inputs']['sparse_prefit_verified'] = proof_ref
    base['execution']['prerequisites'].append(dict(stage='sparse_prefit_verified',
        receipt=receipt_ref, control=proof_ref))
    validate_policy(base)
    save(P + STEM + '.json', base)
    print(dict(profile=P + STEM + '.json', new_arrays=len(new), catalogue=102))


if __name__ == '__main__':
    main()
