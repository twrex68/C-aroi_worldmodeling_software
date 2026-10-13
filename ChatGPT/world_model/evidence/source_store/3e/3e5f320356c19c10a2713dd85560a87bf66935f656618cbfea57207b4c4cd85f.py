"""Fresh source-admission profiles; never changes the running erosion plan."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy

HOLD = 'texture_admission_v1'


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('stage', choices=('setup', 'dependencies', 'plan', 'verify', 'part')); ap.add_argument('--part', type=int)
    a = ap.parse_args()
    if a.stage == 'setup':
        edits = {
            'plan_carrand_remaining_sources_v1.py': ('plan_carrand_texture_sources_v1.py', [
                ('skip=cfg[\'already_prepared_regions\'];assert skip==[4,12,121,143]', "skip=cfg['already_prepared_regions'];assert skip==deps['existing_prepared_regions']"),
                ('assert len(regions)==63 and not any', 'assert len(regions)==len(deps[\'source_regions\']) and not any'),
                ("set(skip).issubset({r['label'] for r in deps['source_regions']})", "set(skip).isdisjoint({r['label'] for r in deps['source_regions']})"),
                ('CARRAND_REMAINING_SOURCE_PLANS_v1.json', 'CARRAND_TEXTURE_SOURCE_PLANS_v1.json'),
                ('All remaining63 source regions', 'All additional texture source regions')]),
            'verify_carrand_remaining_sources_v1.py': ('verify_carrand_texture_sources_v1.py', [
                ("assert certified['inputs']['candidate']==cfg['inputs']['dependencies']", "assert certified==deps and certified['checks']['candidate_membership_independently_replayed']"),
                ("if r['label'] not in [4,12,121,143]", "if r['label'] not in deps['existing_prepared_regions']"),
                ('len(summaries)==63', "len(summaries)==len(deps['source_regions'])"),
                ('CARRAND_REMAINING_SOURCE_PLANS_VERIFIED_v1.json', 'CARRAND_TEXTURE_SOURCE_PLANS_VERIFIED_v1.json')])}
        for old, (new, replacements) in edits.items():
            source = (ROOT/T/old).read_text(encoding='utf-8-sig')
            for before, after in replacements:
                assert source.count(before)==1, (old, before)
                source = source.replace(before, after)
            with (ROOT/T/new).open('x', encoding='utf-8') as f:
                f.write(source)
        print('Fresh generalized source producer and independent physical verifier created.'); return
    if a.stage == 'dependencies':
        cfg = read(P+'carrand_texture_growth_dependencies_v2.json')
        module = 'plan_carrand_texture_admission_v1'; stem = 'carrand_texture_admission_dependencies_v1'
        r, rr = passed('carrand_texture_growth_dependencies_v2')
        cfg['inputs']['candidate'] = r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='texture_growth_inventory', receipt=rr, control=r['result']['control']))
        cfg['inputs']['held_passes'] = read(cfg['inputs']['growth_dependencies']['path'])['inputs']['held_passes']
    else:
        base = 'carrand_remaining_source_part_01_v1' if a.stage == 'part' else 'carrand_remaining_source_plans_v1'
        cfg = read(P+base+'.json')
        r, rr = passed('carrand_texture_admission_dependencies_v1'); d = read(r['result']['control']['path'])
        assert not d['held_passes'] and not d['existing_regions_reached_by_pass_closure'], 'Saddle preparation must be admitted before this no-pass source path'
        cfg['inputs']['dependencies'] = r['result']['control']; cfg['inputs']['verified'] = r['result']['control']
        cfg['already_prepared_regions'] = d['existing_prepared_regions']
        cfg['execution']['prerequisites'].append(dict(stage='texture_admission_dependencies', receipt=rr, control=r['result']['control']))
        if a.stage == 'plan':
            module = 'plan_carrand_texture_sources_v1'; stem = 'carrand_texture_source_plans_v1'
        else:
            r, rr = passed('carrand_texture_source_plans_v1'); cfg['inputs']['plan'] = r['result']['control']
            cfg['execution']['prerequisites'].append(dict(stage='texture_source_plans', receipt=rr, control=r['result']['control']))
            if a.stage == 'verify':
                module = 'verify_carrand_texture_sources_v1'; stem = 'carrand_texture_source_plans_verified_v1'
            else:
                r, rr = passed('carrand_texture_source_plans_verified_v1'); cfg['inputs']['plan_verification'] = r['result']['control']
                cfg['execution']['prerequisites'].append(dict(stage='texture_source_plans_verified', receipt=rr, control=r['result']['control']))
                cfg['part'] = a.part; module = 'export_carrand_preparation_context_v4'; stem = 'carrand_texture_region_source_part_%02d_v1'%a.part
    cfg['inputs']['boundary_hold'] = ref(E+'carrand_continuation_chain_v2/HOLD_'+HOLD+'.json')
    cfg['inputs']['boundary_ack'] = ref(E+'carrand_continuation_chain_v2/ACK_'+HOLD+'.json')
    ack = read(cfg['inputs']['boundary_ack']['path'])
    assert ack['controller_pid']==21780 and not ack['worker_active'] and ack['hold']==cfg['inputs']['boundary_hold']
    assert not (ROOT/E/('carrand_continuation_chain_v2/RELEASE_'+HOLD+'.json')).exists()
    cfg['worker_module'] = module; cfg['worker_source'] = ref(T+module+'.py')
    cfg['algorithm_signature'] = 'carrand-texture-source-admission-v1|'+cfg['worker_source']['sha256']
    deps = read(cfg['inputs']['provenance_dependencies']['path']); sources = {r['path']: r for r in deps['sources']}
    for name in ('prepare_carrand_texture_admission_v1.py', 'plan_carrand_texture_admission_v1.py',
                 'plan_carrand_texture_sources_v1.py', 'verify_carrand_texture_sources_v1.py',
                 'carrand_durable_metadata_v1.py', module+'.py'):
        sources[T+name] = ref(T+name)
    deps['sources'] = [sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json', deps); cfg['inputs']['provenance_dependencies'] = ref(P+stem+'_dependencies.json')
    validate_policy(cfg); save(P+stem+'.json', cfg); print(E+stem+'.json')


if __name__ == '__main__':
    main()
