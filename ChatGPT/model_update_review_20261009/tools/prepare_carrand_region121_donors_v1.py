"""Complete and independently check actual Region 121 nonlocal operands."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, save, passed
from launch_carrand_scoped_worker_v5 import validate_policy


def derive(old, new, replacements):
    text = (ROOT/T/old).read_text(encoding='utf-8')
    for before, after in replacements:
        assert text.count(before) == 1, before
        text = text.replace(before, after)
    with (ROOT/T/new).open('x', encoding='utf-8') as f:
        f.write(text)


def main(stage):
    cfg = read(P+'carrand_fit_region_121_context_verified_v3.json')
    attempt = read(E+'carrand_fit_region_121_context_verified_v3.json')
    assert not attempt['passed'] and attempt['accounting']['active_processes'] == 0 and not attempt['changed']
    control = read(attempt['result']['control']['path'])
    assert [k for k, v in control['checks'].items() if not v] == [
        'all_needed_fjord_water_donors_inside_complete_context', 'all_tile_stamp_clock_donors_complete']
    cfg['inputs']['context_attempt'] = attempt['result']['control']
    cfg['inputs']['global_groups'] = ref(E+'carrand_global_pass_donors_v1.work/CARRAND_GLOBAL_POSTPASS_UPLAND_GROUPS_v1.json')
    if stage == 'build':
        module = 'complete_carrand_region121_donors_v1'
        derive('complete_carrand_region143_donors_v1.py', module+'.py', [
            ('from carrand_fit_region_context_reader_v2 import context', 'from carrand_fit_region_context_reader_v3 import context'),
            ("v=terrain.sample_native(ry,rx);wet=v['kind']==1;island=v['kind']==2",
             "v=terrain.sample_native(ry,rx);wet=v['kind']==1;island=v['kind']==2;bank=v['bank_core']&(v['bank_contributors']>0)"),
            ('full[ly[island],lx[island]]=False', 'full[ly[island|bank],lx[island|bank]]=False'),
            ('not bool(full[ly[island],lx[island]].any())', 'not bool(full[ly[island|bank],lx[island|bank]].any())'),
            ('minimum_water_donor_clearance_px=float(margin.min())', 'minimum_water_donor_clearance_px=float(margin.min()) if margin.size else None'),
            ("'CARRAND_REGION143_NONLOCAL_DONORS_v1.npz'", "'CARRAND_REGION121_NONLOCAL_DONORS_v1.npz'"),
            ("'CARRAND_REGION143_NONLOCAL_DONORS_v1.json'", "'CARRAND_REGION121_NONLOCAL_DONORS_v1.json'"),
            ('actual_islands_dry=island_dry', 'actual_islands_and_inner_banks_dry=island_dry')])
        name = 'carrand_fit_region_121_donors_v1'
        cfg['search_padding_px'] = 384
    else:
        module = 'verify_carrand_region121_donors_v1'
        derive('verify_carrand_region143_donors_v1.py', module+'.py', [
            ('from carrand_fit_region_context_reader_v2 import context', 'from carrand_fit_region_context_reader_v3 import context'),
            ("row[k==1]=True;row[k==2]=False;expected[y-cb[0],xx-cb[2]]=row",
             "row[k==1]=True;row[(k==2)|(v['bank_core']&(v['bank_contributors']>0))]=False;expected[y-cb[0],xx-cb[2]]=row"),
            ("'CARRAND_REGION143_NONLOCAL_DONORS_VERIFIED_v1.json'", "'CARRAND_REGION121_NONLOCAL_DONORS_VERIFIED_v1.json'")])
        name = 'carrand_fit_region_121_donors_verified_v1'
        r, rr = passed('carrand_fit_region_121_donors_v1')
        cfg['inputs']['donors'] = r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='complete_donors', receipt=rr, control=r['result']['control']))
    cfg['worker_module'] = module; cfg['worker_source'] = ref(T+module+'.py')
    deps = read(cfg['inputs']['provenance_dependencies']['path'])
    sources = {r['path']: r for r in deps['sources']}
    for p in (T+module+'.py', T+'prepare_carrand_region121_donors_v1.py'):
        sources[p] = ref(p)
    deps['sources'] = [sources[k] for k in sorted(sources)]
    save(P+name+'_dependencies.json', deps)
    cfg['inputs']['provenance_dependencies'] = ref(P+name+'_dependencies.json')
    validate_policy(cfg); save(P+name+'.json', cfg)
    print(E+name+'.json')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('stage', choices=['build', 'verify'])
    main(parser.parse_args().stage)
