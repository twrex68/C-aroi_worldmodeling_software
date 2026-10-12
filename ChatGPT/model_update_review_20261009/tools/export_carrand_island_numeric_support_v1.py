"""Retain complete selected island membership and original source predicates."""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_context_v1 import Members


def worker(report, profile):
    cfg = load_json(profile)
    for key, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], key
    docs = {k: read(cfg['inputs'][k]) for k in ('land','eligibility','recipes','groups','lone_support')}
    rules = arrays(docs['eligibility']['payloads']['remap'])
    recipes = arrays(docs['recipes']['payload'])
    land_map = arrays(docs['land']['payloads']['nonmain_land'])['provisional_to_final']
    legacy_map = rules['provisional_to_final']
    legacy_selected = recipes['build_legacy_component']
    contract_selected = recipes['contract_body']
    for key in ('land','eligibility','groups'):
        for ref in docs[key]['payloads'].values():
            assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256']
    path = lambda k: ROOT/cfg['inputs'][k]['path']
    source = Members(dict(cls=(path('partition'),'cls'),lake=(path('partition'),'lake_id'),protect=(path('aux'),'protect'),
        body=(ROOT/docs['land']['payloads']['provisional_labels']['path'],'provisional_land_component'),
        legacy=(ROOT/docs['eligibility']['payloads']['provisional_legacy']['path'],'provisional_legacy_land_component'),
        final_type=(ROOT/docs['groups']['payloads']['type']['path'],'upl_type'),
        final_group=(ROOT/docs['groups']['payloads']['group']['path'],'upl_group')))
    h,w=source.shape
    chunks={k:[] for k in ('native_index','inventory_body','legacy_component','cls','source_protect','source_free','final_type','final_group')}
    for y in range(0,h,48):
        v=source.rows(min(48,h-y));body=land_map[v['body']];legacy=legacy_map[v['legacy']]
        selected=contract_selected[body] | legacy_selected[legacy]
        flat=np.flatnonzero(selected)
        if not len(flat):continue
        held=((v['protect'] & np.uint8(0xbf))>0) | np.isin(v['cls'],(0,1,2,3)) | (v['lake']>0)
        free=~held & np.isin(v['cls'],(6,8,9,11,12))
        chunks['native_index'].append((flat+y*w).astype(np.int32))
        for key,value in (('inventory_body',body),('legacy_component',legacy),('cls',v['cls']),('source_protect',held),('source_free',free),('final_type',v['final_type']),('final_group',v['final_group'])):
            picked=value.ravel()[flat]
            if key in ('inventory_body','legacy_component'):picked=picked.astype(np.uint16)
            chunks[key].append(picked)
    source.close()
    data={k:np.concatenate(v) for k,v in chunks.items()};del chunks
    lone=arrays(docs['lone_support']['payload']);li=lone['native_index'];positions=np.searchsorted(li,data['native_index']);take=np.flatnonzero(positions<len(li));take=take[li[positions[take]]==data['native_index'][take]]
    data['prior_lone_group']=np.zeros(len(data['native_index']),np.uint16)
    data['prior_lone_group'][take]=10000+lone['candidate_component'][positions[take]]
    del lone,li,positions,take
    legacy_rows=[r for r in docs['eligibility']['legacy_components'] if legacy_selected[r['label']]]
    contract_rows=[r for r in docs['land']['components'] if contract_selected[r['label']]]
    checks=dict(native_indices_unique_sorted=bool(np.all(np.diff(data['native_index'])>0)),
        all_selected_legacy_components_complete=all(int((data['legacy_component']==r['label']).sum())==r['cells'] for r in legacy_rows),
        all_selected_contract_bodies_complete=all(int((data['inventory_body']==r['label']).sum())==r['px'] for r in contract_rows),
        original_legacy_free_counts_exact=all(int(((data['legacy_component']==r['label']) & data['source_free']).sum())==r['free_cells'] for r in legacy_rows),
        original_contract_cell_counts_exact=all(int(((data['inventory_body']==r['label']) & (data['final_group']==25000+r['label'])).sum())==int(rules['contract_candidate_cells'][r['label']]) for r in contract_rows),
        contract_and_legacy_recipes_disjoint=not bool((contract_selected[data['inventory_body']] & legacy_selected[data['legacy_component']]).any()))
    assert all(checks.values()),checks
    payload=report.parent/'CARRAND_ISLAND_NUMERIC_SUPPORT_v1.npz'
    with payload.open('xb') as f:np.savez_compressed(f,**data)
    control=report.parent/'CARRAND_ISLAND_NUMERIC_SUPPORT_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],checks=checks,native_shape=[h,w],cells=len(data['native_index']),
        legacy_components=legacy_rows,contract_bodies=contract_rows,legacy_free_cells=sum(r['free_cells'] for r in legacy_rows),
        contract_cells=int(sum(rules['contract_candidate_cells'][r['label']] for r in contract_rows)),
        maximum_legacy_bbox_cells=max((r['bbox'][1]-r['bbox'][0])*(r['bbox'][3]-r['bbox'][2]) for r in legacy_rows),
        maximum_contract_padded_bbox_cells=max((r['bbox'][1]-r['bbox'][0]+2)*(r['bbox'][3]-r['bbox'][2]+2) for r in contract_rows),
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
        scope='Complete selected island bodies and original protection/free predicates, retained whole prepass groups and prior lone groups. Geometry, recipes and region/fjord precedence remain unchanged. No numerical island terrain generated.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=control.relative_to(ROOT).as_posix(),**file_identity(control))))
