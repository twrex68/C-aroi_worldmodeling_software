import json, sys
print('run | lam | e99 | s | s_cell p10/50/90 | plain r5 p10/p50/p90 | r9 | smooth | coh | pits | mean all/kept | cap5 all | excl cap5 | seam across/kept p50')
for n in sys.argv[1:]:
    d=json.load(open(f'logs/{n}.measure.json')); g=list(d['groups'].values())[0]; f=g.get('v32_fit') or {}
    sc=f.get('fit') and None
    rep=json.load(open(f'runs/{n}/report.json')); hh=(rep.get('hill_headroom_v32') or {}).get('groups') or [{}]
    loc=hh[0].get('scale','')
    scell='-'
    if loc.startswith('local'):
        scell=json.loads(loc[7:])['s_cell_p10_p50_p90']
    fin=hh[0].get('final',{})
    print(n,'|',f.get('lam'),'|',f.get('e99_prime'),'|',f.get('s'),'|',scell,'|',g['plain']['relief5_p10_p50_p90'],'|',g['plain']['relief9km_p50'],'|',g['plain']['smooth_lt10'],'|',(g['coherence_kept'] or {}).get('p50'),'|',g['pits_gt1m_share'],'|',g['rel_err_all'],'/',g['rel_err_kept'],'|',g['within5_cap_v32'],'|',fin.get('within5_cap_all'),(fin.get('excluded') or {}).get('px'),'|',(g.get('seam_step_m') or {}).get('across_p50_p90'),(g.get('seam_step_m') or {}).get('kept_p50_p90'))
