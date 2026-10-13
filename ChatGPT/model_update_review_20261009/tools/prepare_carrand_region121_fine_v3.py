"""Bind full Region 121 resampling to the independently proved dry-outlet fix."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, save, passed
from prepare_carrand_region121_donors_v1 import derive
from launch_carrand_scoped_worker_v5 import validate_policy

DRIVER = 'ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py'
STAGES = ('start', 'k', 'd', 'u', 'acc', 'rounding', 'verify')


def setup():
    derive('build_carrand_fit_region_fine_start_v3.py', 'build_carrand_fit_region_fine_start_v4.py', [
        ('import sys\n', 'import sys\nimport saral_driver_controls_v2 as SARAL\n'),
        ('    del src\n', "    dry_control=dict(fixed=wet|island|inner,wet=wet)\n    del src\n"),
        ('    own_c=own[rnn];outlets=', '    ot=SARAL.keep_dry_outlets(ot,dry_control)\n    own_c=own[rnn];outlets='),
        ('    b=zs_t.astype(np.float64);', '    outlets=SARAL.keep_dry_outlets(outlets,dry_control,rows=rnn)\n    b=zs_t.astype(np.float64);'),
        ("'CARRAND_FIT_REGION_FINE_START_v3.npz'", "'CARRAND_FIT_REGION_FINE_START_v4.npz'"),
        ("'CARRAND_FIT_REGION_FINE_START_v3.json'", "'CARRAND_FIT_REGION_FINE_START_v4.json'")])
    derive('verify_carrand_fit_region_fine_grid_v3.py', 'verify_carrand_fit_region_fine_grid_v4.py', [
        ('import sys\n', 'import sys\nimport saral_driver_controls_v2 as SARAL\n'),
        ("    cls = source_fields(cfg, prep, ('cls',))['cls']",
         "    fields=source_fields(cfg,prep,('cls','wet','island','saral_native_inner_bank'))\n"
         "    cls=fields['cls'];wet=fields['wet'];inner=fields['saral_native_inner_bank']\n"
         "    dry_control=dict(fixed=wet|fields['island']|inner,wet=wet)\n    del fields"),
        ('    assert ot.any()', '    ot=SARAL.keep_dry_outlets(ot,dry_control)\n    assert ot.any()'),
        ('    env = dict(np=np, Ht=Ht,', "    env = dict(SARAL=SARAL,job=dict(saral_controls=dry_control),np=np, Ht=Ht,"),
        ("    checks['all_four_parameters_present'] = set(params) == {'K', 'D', 'U', 'acc'}",
         "    checks['native_inner_banks_nonoutlets']=not bool(ot[inner].any())\n"
         "    old=load_json(bound(cfg['inputs']['failed_fine_start']))\n"
         "    assert not old['passed']\n"
         "    with np.load(bound(old['payload']),allow_pickle=False) as before,np.load(bound(start['payload']),allow_pickle=False) as after:\n"
         "        checks['correction_preserves_payload_field_set']=set(before.files)==set(after.files)\n"
         "        for key in before.files:\n"
         "            if key!='packed_outlets':checks['correction_preserves_'+key]=np.array_equal(before[key],after[key],equal_nan=True)\n"
         "        oldouts=np.unpackbits(before['packed_outlets'],axis=1,count=Wt,bitorder='little').astype(bool)\n"
         "        delta=oldouts!=outs\n"
         "        checks['only_eighteen_protected_bank_outlets_removed']=int(delta.sum())==18 and bool(oldouts[delta].all()) and not bool(outs[delta].any()) and bool(bank[delta].all())\n"
         "    checks['all_four_parameters_present'] = set(params) == {'K', 'D', 'U', 'acc'}"),
        ("'CARRAND_FIT_REGION_FINE_GRID_VERIFIED_v3.json'", "'CARRAND_FIT_REGION_FINE_GRID_VERIFIED_v4.json'")])


def prepare(stage):
    suffix={'start':'fine_start','rounding':'return_rounding','verify':'fine_verified'}.get(stage,'fine_'+stage)
    module={'start':'build_carrand_fit_region_fine_start_v4','rounding':'verify_carrand_fit_region_return_rounding_v2',
            'verify':'verify_carrand_fit_region_fine_grid_v4'}.get(stage,'build_carrand_fit_region_fine_parameters_v1')
    cfg=read(P+'carrand_fit_region_143_'+suffix+'_v3.json')
    jobs=[('preparation','carrand_fit_region_121_preparation_verified_v1'),
          ('source','carrand_region121_source_extended_v1'),('extended_source_verified','carrand_region121_source_extended_verified_v1'),
          ('geometry','carrand_fit_region_121_geometry_v1'),('dry_outlet_proof','saral_driver_dry_outlets_verified_v1')]
    cfg['execution']=read(P+'carrand_fit_region_121_geometry_v1.json')['execution'];cfg['execution']['prerequisites']=[]
    if stage!='start':jobs.append(('fine_start','carrand_fit_region_121_fine_start_v3'))
    if stage=='verify':jobs.append(('return_rounding','carrand_fit_region_121_return_rounding_v3'))
    for key,stem in jobs:
        r,rr=passed(stem);cfg['inputs'][key]=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage={'source':'native_source','preparation':'driver_preparation'}.get(key,key),receipt=rr,control=r['result']['control']))
    cfg['inputs']['regional_source']=cfg['inputs']['source'];cfg['inputs']['driver']=ref(DRIVER)
    proof=read(cfg['inputs']['dry_outlet_proof']['path']);assert proof['inputs']['driver']==cfg['inputs']['driver']
    failed=read(E+'carrand_fit_region_121_fine_start_v1.json')
    assert not failed['passed'] and failed['accounting']['active_processes']==0 and not failed['changed']
    cfg['inputs']['failed_fine_start']=failed['result']['control']
    if stage=='verify':
        cfg['parameters']=[]
        for key in ('k','d','u','acc'):
            r,rr=passed('carrand_fit_region_121_fine_'+key+'_v3');cfg['parameters'].append(dict(receipt=rr,control=r['result']['control']))
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for path in [DRIVER]+[T+n for n in (module+'.py','carrand_fit_region_native_source_v2.py','saral_driver_controls_v2.py','prepare_carrand_region121_fine_v3.py')]:sources[path]=ref(path)
    deps['sources']=[sources[k] for k in sorted(sources)]
    stem='carrand_fit_region_121_'+suffix+'_v3';save(P+stem+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json');validate_policy(cfg);save(P+stem+'.json',cfg)
    print(E+stem+'.json')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['setup',*STAGES]);args=p.parse_args()
    setup() if args.stage=='setup' else prepare(args.stage)
