import json, sys
names=sys.argv[1:]
keys=['mean_m','ruled_mean_m','rel_err_all','rel_err_kept','within5_cap_v32','within5_ceiling_driver','raw_minus_mean_m_p10_p50_p90_p99','raw_relief5_plain_p50','pits_gt1m_share','pits_raw_gt1m_share','pits_p99_depth_m','excluded_px']
for n in names:
    d=json.load(open(f'logs/{n}.measure.json'))
    for g,v in d['groups'].items():
        print(f'== {n} group {g} px {v["px"]}')
        print('  ', {k:v.get(k) for k in keys})
        for s in ('plain','hills','excluded'):
            if s in v: print('  ', s, v[s])
        print('   coh', v.get('coherence_kept'), 'seam', v.get('seam_step_m'))
        if 'v32_fit' in v: print('   fit', v['v32_fit'])
    print('   gates', d['all_green'], {k:x for k,x in (d['gates'] or {}).items() if not x})
