"""Original fine-grid jobs with explicit native-bank carry and proof."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, save, passed
from prepare_carrand_region121_donors_v1 import derive
from launch_carrand_scoped_worker_v5 import validate_policy

STAGES = ('start', 'k', 'd', 'u', 'acc', 'rounding', 'verify')


def setup():
    derive('build_carrand_fit_region_fine_start_v2.py', 'build_carrand_fit_region_fine_start_v3.py', [
        ("('cls','carrand_minimum_land_height_m','island','wet','saved_own')",
         "('cls','carrand_minimum_land_height_m','island','wet','saved_own','saral_native_inner_bank','saral_native_land_target_m')"),
        ('    del src', "    inner=src['saral_native_inner_bank'];native_bank_target=src['saral_native_land_target_m']\n    del src"),
        ("    checks['native_constraint_count_matches_preparation']=len(target)==prep['movable_floor_cells']",
         "    checks['native_inner_banks_not_outlets']=not bool(ot[inner].any())\n"
         "    checks['model_inner_banks_not_outlets']=not bool(outlets[inner[rnn]].any())\n"
         "    checks['model_inner_banks_held']=not bool(own_c[inner[rnn]].any())\n"
         "    checks['inner_bank_heights_equal_approved_native_cast']=np.array_equal(z[inner[rnn]],native_bank_target[rnn][inner[rnn]].astype(z.dtype))\n"
         "    checks['native_constraint_count_matches_preparation']=len(target)==prep['movable_floor_cells']"),
        ("native_bbox=np.array(box),model_shape=np.array(z.shape),rnn=rnn,r0=r0,r1=r1,wr=wr,q0=q0,q1=q1,vq=vq)",
         "native_bbox=np.array(box),model_shape=np.array(z.shape),rnn=rnn,r0=r0,r1=r1,wr=wr,q0=q0,q1=q1,vq=vq,\n"
         "        packed_inner_banks=np.packbits(inner[rnn],axis=1,bitorder='little'),native_inner_bank_index=np.flatnonzero(inner),native_inner_bank_target_m=native_bank_target[inner])"),
        ("'CARRAND_FIT_REGION_FINE_START_v2.npz'", "'CARRAND_FIT_REGION_FINE_START_v3.npz'"),
        ("'CARRAND_FIT_REGION_FINE_START_v2.json'", "'CARRAND_FIT_REGION_FINE_START_v3.json'"),
        ("model_floor_above_start_cells=int((floor>z).sum()),geometry=fingerprints,",
         "model_floor_above_start_cells=int((floor>z).sum()),geometry=fingerprints,\n"
         "        native_inner_bank_cells=int(inner.sum()),model_inner_bank_cells=int(inner[rnn].sum()),\n"
         "        native_inner_bank_outlets=int(ot[inner].sum()),model_inner_bank_outlets=int(outlets[inner[rnn]].sum()),")])
    derive('verify_carrand_fit_region_fine_grid_v2.py', 'verify_carrand_fit_region_fine_grid_v3.py', [
        ("    checks['all_four_parameters_present'] = set(params) == {'K', 'D', 'U', 'acc'}",
         "    with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:\n"
         "        inner=f['saral_native_inner_bank'];target=f['saral_native_land_target_m']\n"
         "    Hc=start['model_shape'][0];fy=Hc/Ht;rnn=np.clip(np.rint((np.arange(Hc)+.5)/fy-.5).astype(int),0,Ht-1)\n"
         "    with np.load(bound(start['payload']),allow_pickle=False) as f:\n"
         "        bank=np.unpackbits(f['packed_inner_banks'],axis=1,count=Wt,bitorder='little').astype(bool)\n"
         "        outs=np.unpackbits(f['packed_outlets'],axis=1,count=Wt,bitorder='little').astype(bool)\n"
         "        owned=np.unpackbits(f['packed_owned'],axis=1,count=Wt,bitorder='little').astype(bool)\n"
         "        checks['all_native_inner_bank_indices_exact']=np.array_equal(f['native_inner_bank_index'],np.flatnonzero(inner))\n"
         "        checks['all_authoritative_inner_bank_targets_exact']=np.array_equal(f['native_inner_bank_target_m'],target[inner])\n"
         "        checks['model_inner_bank_registration_exact']=np.array_equal(bank,inner[rnn])\n"
         "        checks['all_model_inner_banks_held_nonoutlets']=not bool((bank&(owned|outs)).any())\n"
         "        checks['all_model_inner_bank_start_heights_exact']=np.array_equal(f['z_start'][bank],target[rnn][bank].astype(np.float32))\n"
         "    checks['all_four_parameters_present'] = set(params) == {'K', 'D', 'U', 'acc'}"),
        ("'CARRAND_FIT_REGION_FINE_GRID_VERIFIED_v2.json'", "'CARRAND_FIT_REGION_FINE_GRID_VERIFIED_v3.json'"),
        ("model_shape=start['model_shape'], model_cells=start['model_cells'], model_owned_cells=start['model_owned_cells'],",
         "model_shape=start['model_shape'], model_cells=start['model_cells'], model_owned_cells=start['model_owned_cells'],\n"
         "                   native_inner_bank_cells=int(inner.sum()),model_inner_bank_cells=int(bank.sum()),")])


def prepare(stage):
    suffix = {'start': 'fine_start', 'rounding': 'return_rounding', 'verify': 'fine_verified'}.get(stage, 'fine_'+stage)
    module = {'start': 'build_carrand_fit_region_fine_start_v3', 'rounding': 'verify_carrand_fit_region_return_rounding_v2',
              'verify': 'verify_carrand_fit_region_fine_grid_v3'}.get(stage, 'build_carrand_fit_region_fine_parameters_v1')
    cfg = read(P+'carrand_fit_region_143_'+suffix+'_v3.json')
    prep, pr = passed('carrand_fit_region_121_preparation_verified_v1')
    source, sr = passed('carrand_region121_source_extended_v1')
    verified, vr = passed('carrand_region121_source_extended_verified_v1')
    geo, gr = passed('carrand_fit_region_121_geometry_v1')
    cfg['inputs'].update(preparation=prep['result']['control'], regional_source=source['result']['control'],
        source=source['result']['control'], extended_source_verified=verified['result']['control'], geometry=geo['result']['control'])
    cfg['execution'] = read(P+'carrand_fit_region_121_geometry_v1.json')['execution']
    cfg['execution']['prerequisites'] = [dict(stage=k, receipt=r, control=c['result']['control']) for k, r, c in (
        ('native_source', sr, source), ('source_verified', vr, verified), ('driver_preparation', pr, prep), ('geometry', gr, geo))]
    if stage != 'start':
        r, rr = passed('carrand_fit_region_121_fine_start_v1'); cfg['inputs']['fine_start'] = r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='fine_start', receipt=rr, control=r['result']['control']))
    if stage == 'verify':
        r, rr = passed('carrand_fit_region_121_return_rounding_v1'); cfg['inputs']['return_rounding'] = r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='return_rounding', receipt=rr, control=r['result']['control']))
        cfg['parameters'] = []
        for key in ('k', 'd', 'u', 'acc'):
            r, rr = passed('carrand_fit_region_121_fine_'+key+'_v1'); cfg['parameters'].append(dict(receipt=rr, control=r['result']['control']))
    cfg['worker_module'] = module; cfg['worker_source'] = ref(T+module+'.py')
    deps = read(cfg['inputs']['provenance_dependencies']['path']); sources = {r['path']: r for r in deps['sources']}
    for n in (module+'.py', 'carrand_fit_region_native_source_v2.py', 'prepare_carrand_region121_fine_v1.py'):
        sources[T+n] = ref(T+n)
    deps['sources'] = [sources[k] for k in sorted(sources)]
    stem = 'carrand_fit_region_121_'+suffix+'_v1'; save(P+stem+'_dependencies.json', deps)
    cfg['inputs']['provenance_dependencies'] = ref(P+stem+'_dependencies.json'); validate_policy(cfg); save(P+stem+'.json', cfg)
    print(E+stem+'.json')


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('stage', choices=['setup', *STAGES]); args = p.parse_args()
    setup() if args.stage == 'setup' else prepare(args.stage)
