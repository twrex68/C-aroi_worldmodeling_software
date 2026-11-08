"""Create a fresh bounded context profile for an original Carrand driver tile."""
import argparse

from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_bounded_job_v1 import ROOT
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tile-id', type=int, required=True)
    a = ap.parse_args()
    census, _ = passed('carrand_owned_missing_tiles_v1')
    rows = read(census['result']['control']['path'])['tiles']
    selected = next((row for row in rows if row['tile_id'] == a.tile_id), None)
    if selected is None or selected['counts']['missing'] <= 0:
        raise ValueError('No affected original owner tile')
    stem = f'carrand_general_owner{a.tile_id}_context_v2'
    for suffix in ('.json', '_dependencies.json'):
        if (ROOT / (P + stem + suffix)).exists():
            raise FileExistsError(P + stem + suffix)
    template = read(P + 'carrand_tile34_context_v1.json')
    cfg = dict(template)
    cfg['selection'] = dict(tile_id=a.tile_id, group_ids=selected['group_ids'])
    cfg['inputs'] = dict(template['inputs'])
    cfg['inputs']['owner_census'] = census['result']['control']
    cfg['execution'] = dict(template['execution'])
    cfg['worker_module'] = 'export_carrand_general_owner_context_v2'
    cfg['worker_source'] = ref(T + 'export_carrand_general_owner_context_v2.py')
    cfg['algorithm_signature'] = f'carrand-general-owner{a.tile_id}-current-context-v2'
    deps = read(template['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    sources[T + 'export_carrand_general_owner_context_v2.py'] = cfg['worker_source']
    sources[T + 'prepare_carrand_general_owner_context_v2.py'] = ref(T + 'prepare_carrand_general_owner_context_v2.py')
    deps['sources'] = [sources[key] for key in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg['inputs']['provenance_dependencies'] = ref(P + stem + '_dependencies.json')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', tile=a.tile_id,
               owned_growth=selected['counts']['growth'], missing=selected['counts']['missing']))


if __name__ == '__main__':
    main()
