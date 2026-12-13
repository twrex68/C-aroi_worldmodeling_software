"""Independently reopen the district review and reverse-order signed native dispatch."""
import argparse
from collections import Counter,defaultdict
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import unittest
import numpy as np
from world_model.harness.replay_release import REPO,MODEL,read,digest,require
from world_model.harness import order_release as rel
from world_model.harness.ticket_budget import QUEUE
from world_model.obligations import declared
from world_model.safe_io import write_new_json

def run(root,out):
    out.mkdir(parents=True,exist_ok=True)
    D=rel.D
    folder=next(p.parent for p in sorted(D.glob('review_r*/out/RECEIVING_ORDER.odt'),reverse=True))
    order=read(folder/'ORDER.json');rows=read(folder/'ROWS.json'); contacts=read(folder/'CONTACTS.json')
    hashes={}
    for k,src in order['sources'].items():
        p=(root if k=='contracts' else REPO)/src['path']
        require(digest(p)==src['sha256'],'Evidence changed '+k)
        hashes[k]=src['sha256']
    def source(k):
        return read(REPO/order['sources'][k]['path'])
    require(all(digest(REPO/k)==v for k,v in read(D/'INPUTS_v2.json')['sources'].items()),'Original signed sources changed')
    ledger=source('ledger'); blocks=source('blocks'); reg=source('registry')
    expected={r['instance']:r for r in ledger['instances']}
    ids={r['id'] for r in rows}
    require(len(rows)==len(ids)==105 and ids==expected.keys(),'Row roster mismatch')
    auth=source('lookups');require(auth['registry_sha256']==hashes['registry'] and ids<=auth['places'].keys(),'Lookup mismatch')
    memberships=defaultdict(Counter)
    for b in blocks['rows']:
        for label,count in b[blocks['columns'].index('routed_origin_labels')]:
            memberships[b[2]][label]+=count
    decisions={i for vals in order['decisions'].values() for i in vals}
    require(decisions==ids and sum(map(len,order['decisions'].values()))==105,'Decision batch incomplete')
    for r in rows:
        i=r['id'];l=expected[i]
        require(r['subtype_status']==l['subtype_status'] and r['class_id']==l['class_id'] and r['decisions'][0]['id']=='ROUTE-'+i
            and set(r['contracts'])=={n['contract_id'] for n in l['neighbours']} and
            {b['native_label']:b['origin_dry_cells'] for b in r['basins']}==memberships[i]
            and all(b['source_obligation'] in auth['places'][i]['hits'] for b in r['basins']),'Row readback '+i)
    raw={c['contract_id']:c for c in read(root/order['sources']['contracts']['path'])['contracts'] if c['sheet']=='lp'}
    require(len(contacts)==111 and set(raw)=={c['id'] for c in contacts},'Contact denominator differs')
    for c in contacts:
        o=raw[c['id']]
        require((c['a'],c['b'],c['crossings'])==(o['a'],o['b'],o['shared_crossings']) and
            all({v['donor'],v['receiver']}=={c['a'],c['b']} for v in c['guide_transitions']),'Contact evidence '+c['id'])
    edges={e['id']:e for e in source('network')['edges']};plans=order['marked'];all_steps={}
    require(len(edges)==19 and edges.keys()==plans.keys(),'Missing marked course')
    for eid,p in plans.items():
        e=edges[eid];require((p['source'],p['receiver'])==(e['flow']['upstream_node'],e['flow']['downstream_node']),'Wrong flow '+eid)
        for s in p['steps']:all_steps[s['id']]=s
    for sid,s in all_steps.items():
        require(all((dep in all_steps and all_steps[dep]['level']<s['level']) or dep.startswith('water/') for dep in s['depends_on']),
            'Downstream prerequisite out of order '+sid)
    require(set(plans['ink-02-e01']['downstream_edges'])=={'ink-01-e01','ink-03-e01'},'Lost divergent lake handoff')
    water=order['water_and_basin_order'];levels={v:i for i,vs in enumerate(water['layers']) for v in vs}
    require(all(levels[p]<levels[k] for k,vs in water['dependencies'].items() for p in vs)
            and water['dependencies']['L2']==['L3'] and water['dependencies']['L6']==['L7']
            and len(water['dependencies']['L4'])==2 and water['dependencies']['P2']==['P2 internal basin']
            and sum(c['status']=='exempt_riftlands' for c in order['basin_controls'].values())==5,'Basin precedence')
    prior=MODEL/'evidence/t002s06'
    old=source('dispatch')['cases'];checkpoint=read(prior/'checkpoint/CHECKPOINT.json')['records'];native={}
    for case in source('tile_bundle')['cases']:
        name=case['folder'];declared.require_inside('lp',case['bbox'],root=root)
        saved=order['strip_plans'][name];reference=old[name]
        points={};cross=defaultdict(set)
        for file in (prior/'clean_r1/out'/name/'reverse').glob('commit-*.json'):
            rec=read(file);blob=file.parent/rec['blob']['path'];owner=rec['state']['writer']
            require(digest(file)==checkpoint[file.relative_to(REPO).as_posix()] and digest(blob)==rec['blob']['sha256'],'Reverse journal changed')
            with np.load(blob,allow_pickle=False) as payload:
                for yx,q in zip(payload['yx'].tolist(),payload['receiver_yx'].tolist(),strict=True):
                    require(tuple(yx) not in points,'Repeated writer')
                    points[tuple(yx)]=(owner,tuple(q))
        for yx,(owner,q) in points.items():
            target=points[q][0]
            if owner!=target:cross[owner,target].add((yx,q))
        require(cross=={(v['donor'],v['receiver']):{(tuple(a),tuple(b)) for a,b in v['pairs_yx']} for v in saved['crossings']}
            and len(points)==saved['finite']==reference['finite'] and saved['writers']==dict(reference['land_writers'],marine=1)
            and saved['tile_handoffs']==len(reference['seams']) and saved['shore_yx']==reference['shore_yx'],'Physical handoff '+name)
        marine={points[q][0] for owner,q in points.values() if owner=='marine'}
        require(marine=={'marine'} and points[tuple(saved['shore_yx'])][0]=='marine','Marine terminal changed')
        native[name]={a+' to '+b:len(v) for (a,b),v in cross.items()}
    require(all(native[b+'_30']==native[b+'_80'] for b in ('p12','p14')),'Span dependence')
    require(set(order['first_physical'])=={r['id'] for r in rows if r['direct_physical_frontier']} and not order['whole_district_frontier'],'Frontier mismatch')
    coast=source('frontages');grid={(v[0],v[1]):v[2] for v in blocks['rows']}
    require(set(order['frontage_first'])=={grid[tuple(map(int,k.split('/')))] for k in coast['dry_samples_by_block']} and
        set(order['review_frontier_union'])==set(order['frontage_first'])|set(order['first_physical']) and
        all(o in order['first_physical'] for o in ['LP-E007','LP-E025','LP-E023']) and
        len(order['outside_ledger'])==1 and source('corprey')['verified'],'Coastal source coverage')
    with ZipFile(folder/'RECEIVING_ORDER.odt') as z:
        content=ET.fromstring(z.read('content.xml'));odttext=' '.join(content.itertext())
        require(z.testzip() is None and all(i in odttext for i in order['first_physical']) and len(list(content.iter()))>100,'ODT readback')
    q=read(QUEUE);t=next(t for t in q['tickets'] if t['id']==rel.TICKET);cl=read(D/'RELEASE.json')['acknowledged_closes']
    require(rel.acknowledged(q,t,cl) and not rel.acknowledged(q,t|{'id':'LP-T004'},cl) and not rel.acknowledged(q,t,cl[::-1])
        and not rel.acknowledged(q|{'cycle':q['cycle']|{'gate_exceptions':1}},t,cl),'Admission scope')
    suite=unittest.defaultTestLoader.loadTestsFromNames(['world_model.tests.test_harness_queue','world_model.tests.test_obligations_gate.GateDecisions'])
    with (out/'SOFTWARE.txt').open('x',encoding='utf8') as f:
        tests=unittest.TextTestRunner(stream=f,verbosity=2).run(suite)
    require(tests.wasSuccessful() and not tests.skipped,'Affected checks failed')
    write_new_json(out/'READBACK.json',dict(passed=True,rows=len(rows),contacts=len(contacts),signed_strips=native,
        first_physical=order['first_physical'],guide_edges=len(edges),guide_steps=len(all_steps),source_sha256=hashes,
        software_tests=tests.testsRun,skips=len(tests.skipped),review=folder.relative_to(REPO).as_posix(),
        outputs={p.name:digest(p) for p in folder.iterdir() if p.is_file()}))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args()
    try:
        run(a.root,a.out)
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf8')
        raise
