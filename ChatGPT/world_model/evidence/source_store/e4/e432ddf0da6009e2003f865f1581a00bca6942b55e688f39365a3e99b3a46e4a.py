"""Serial driver-noise and native preparation profiles for Region 121."""
import argparse
import copy
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, save, passed
from prepare_carrand_region143_noise_v2 import NAMES
from prepare_carrand_region121_donors_v1 import derive
from launch_carrand_scoped_worker_v5 import validate_policy


def setup():
    derive('carrand_fit_region_native_preparation_v2.py', 'carrand_fit_region_native_preparation_v3.py', [
        ('from carrand_fit_region_context_reader_v2 import context', 'from carrand_fit_region_context_reader_v3 import context')])
    derive('build_carrand_fit_region_preparation_v2.py', 'build_carrand_fit_region_preparation_v3.py', [
        ('from carrand_fit_region_native_preparation_v2 import prepare', 'from carrand_fit_region_native_preparation_v3 import prepare'),
        ("    out = {k: np.ascontiguousarray(v) for k, v in out.items()}",
         "    if part == 2:\n        out.update({k: src[k][core] for k in ('saral_native_bank_active','saral_native_valley_active','saral_native_land_target_m','saral_native_inner_bank','carrand_reference_m')})\n"
         "    out = {k: np.ascontiguousarray(v) for k, v in out.items()}"),
        ("f'CARRAND_FIT_REGION_PREPARATION_PART_{part}_v2.npz'", "f'CARRAND_FIT_REGION_PREPARATION_PART_{part}_v3.npz'"),
        ("'CARRAND_FIT_REGION_PREPARATION_v2.json'", "'CARRAND_FIT_REGION_PREPARATION_v3.json'")])
    derive('verify_carrand_fit_region_preparation_v2.py', 'verify_carrand_fit_region_preparation_v3.py', [
        ('from carrand_fit_region_context_reader_v2 import context', 'from carrand_fit_region_context_reader_v3 import context\nfrom carrand_preparation_noise_contract_v1 import expected_noise_calls'),
        ("    checks['all_eleven_original_noise_calls']=set(first['noise_calls'])==set(second['noise_calls'])=={'fjord25','fjord8','fjord60','upland12','upland4','family12','family6','family3','familyk16','familyk8','familyk4'}",
         "    checks.update(expected_noise_calls(cfg,full,src,first,second))"),
        ("    share = float((own & arrays['upl_tr']).sum()/own.sum()); steps = 300 if share >= .9 else 600",
         "    for key in ('saral_native_bank_active','saral_native_valley_active','saral_native_land_target_m','saral_native_inner_bank','carrand_reference_m'):\n"
         "        checks['retained_'+key+'_exact']=arrays[key].dtype==src[key].dtype and np.array_equal(arrays[key],src[key],equal_nan=True)\n"
         "    inner=src['saral_native_inner_bank']\n"
         "    checks['all_inner_banks_protected_nonoutlets']=bool(arrays['driver_protect'][inner].all()) and not bool(arrays['driver_outlets'][inner].any())\n"
         "    checks['inner_banks_excluded_from_growth']=not bool(own[inner].any())\n"
         "    checks['inner_bank_target_cast_exact']=np.array_equal(arrays['zs'][inner],src['saral_native_land_target_m'][inner].astype(arrays['zs'].dtype))\n"
         "    share = float((own & arrays['upl_tr']).sum()/own.sum()); steps = 300 if share >= .9 else 600"),
        ("'CARRAND_FIT_REGION_PREPARATION_VERIFIED_v2.json'", "'CARRAND_FIT_REGION_PREPARATION_VERIFIED_v3.json'"),
        ("fixed_island_cells=int(src['island'].sum()),", "fixed_island_cells=int(src['island'].sum()), fixed_inner_bank_cells=int(inner.sum()),")])


def main(stage):
    if stage == 'setup':
        setup(); return
    donor, dr = passed('carrand_fit_region_121_donors_verified_v1')
    donor_cfg = read(P+'carrand_fit_region_121_donors_verified_v1.json')
    if stage == 'noise':
        support, sr = passed('carrand_fit_region_121_preparation_support_v3')
        for key in NAMES:
            cfg = read(P+'carrand_fit_region_143_noise_'+key+'_v2.json')
            cfg['inputs'].update(preparation_support=support['result']['control'], donors_verified=donor['result']['control'])
            cfg['execution'] = copy.deepcopy(donor_cfg['execution'])
            cfg['execution']['prerequisites'].append(dict(stage='independent_donors', receipt=dr, control=donor['result']['control']))
            validate_policy(cfg); save(P+'carrand_fit_region_121_noise_'+key+'_v1.json', cfg)
        print('Prepared eleven original full-sheet noise jobs.'); return
    checking = stage == 'verify'; suffix = 'verified' if checking else 'part_'+stage
    cfg = read(P+'carrand_fit_region_143_preparation_'+suffix+'_v2.json')
    old_deps = read(cfg['inputs']['provenance_dependencies']['path'])
    cfg['inputs'].update(donor_cfg['inputs']); cfg['parts'] = donor_cfg['parts']; cfg['execution'] = copy.deepcopy(donor_cfg['execution'])
    cfg['inputs']['donors_verified'] = donor['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='independent_donors', receipt=dr, control=donor['result']['control']))
    cfg['noises'] = {}
    for key in NAMES:
        r, rr = passed('carrand_fit_region_121_noise_'+key+'_v1')
        cfg['noises'][key] = r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='noise_'+key, receipt=rr, control=r['result']['control']))
    if stage == '2' or checking:
        r, rr = passed('carrand_fit_region_121_preparation_part_1_v1')
        cfg['inputs'].update(primary=r['result']['control'], primary_receipt=rr)
    if checking:
        r, rr = passed('carrand_fit_region_121_preparation_part_2_v1')
        cfg['inputs'].update(secondary=r['result']['control'], secondary_receipt=rr)
    else:
        cfg['part'] = int(stage)
    module = 'verify_carrand_fit_region_preparation_v3' if checking else 'build_carrand_fit_region_preparation_v3'
    cfg['worker_module'] = module; cfg['worker_source'] = ref(T+module+'.py')
    deps = read(donor_cfg['inputs']['provenance_dependencies']['path'])
    sources = {r['path']: r for d in (old_deps, deps) for r in d['sources']}
    for n in ('prepare_carrand_region121_driver_v1.py', 'carrand_fit_region_native_preparation_v3.py',
              'build_carrand_fit_region_preparation_v3.py', 'verify_carrand_fit_region_preparation_v3.py',
              'carrand_preparation_noise_contract_v1.py'):
        sources[T+n] = ref(T+n)
    deps['sources'] = [sources[k] for k in sorted(sources)]
    stem = 'carrand_fit_region_121_preparation_'+suffix+'_v1'
    save(P+stem+'_dependencies.json', deps); cfg['inputs']['provenance_dependencies'] = ref(P+stem+'_dependencies.json')
    validate_policy(cfg); save(P+stem+'.json', cfg); print(E+stem+'.json')


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('stage', choices=['setup', 'noise', '1', '2', 'verify'])
    main(p.parse_args().stage)
