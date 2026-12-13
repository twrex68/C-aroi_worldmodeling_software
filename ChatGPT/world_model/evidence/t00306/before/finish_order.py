"""Add explicit receiving-node prerequisites, scoped conflicts and independent schedules."""
from collections import defaultdict
from graphlib import TopologicalSorter
from world_model.harness.replay_release import require

def finish(order,rows,contacts,blocks_by_id):
    for r in rows:
        r['district_dry_cells']=sum(b['dry_binding_cells'] for b in blocks_by_id[r['id']])
        r['ruled_origin_dry_cells']=sum(v['origin_dry_cells'] for v in r['basins'])
        r['outside_ruled_origin_dry_cells']=r['district_dry_cells']-r['ruled_origin_dry_cells']
        require(r['outside_ruled_origin_dry_cells']>=0,'Double counted overlapping basin labels')
        r['source_keys']=['ledger','blocks','lookups']
        r['whole_district_ready']=False
    graph={}
    def add(n,dep=None):
        if n not in graph:graph[n]=set()
        if dep:
            graph.setdefault(dep,set());graph[n].add(dep)
    for r in order['four_lake_reaches']:add(r['upstream'],r['downstream'])
    add('falls_head','marine:Carrand Falls')
    for label,yx in zip(('north','east'),order['lake_handoff']['outlet_sea_yx']):
        add('native lake 2','marine:'+str(yx))
    for basin,c in order['basin_controls'].items():
        if c['status']=='exempt_riftlands':
            add(basin,'Riftlands surface-route exemption')
        elif c['status']=='endorheic':
            add(basin,'P2 internal basin')
        else:
            for leg in c['legs']:
                rec=leg.get('receiver_basin') or leg.get('named_water_body') or ('native lake '+str(leg['partition_lake_id']) if leg.get('partition_lake_id') else
                    leg['receiver_kind']+':'+str(leg['ledger_point_yx']))
                add(basin,rec)
    add('Libera approach','Minith passage');add('Kunis approach','Minith passage')
    add('Sana Ger outlet','Libera approach');add('Corprey outlet','Kunis approach')
    topo=TopologicalSorter(graph);topo.prepare();layers=[]
    while topo.is_active():
        ready=sorted(topo.get_ready());layers.append(ready);topo.done(*ready)
    order['water_and_basin_order']=dict(dependencies={k:sorted(v) for k,v in graph.items()},layers=layers,
        note='Water, internal-basin and exemption controls precede their consumers. Basin-to-basin precedence does not assign whole source districts.')
    order['decision_groups']={'basin':'Identify unresolved corridor or uncovered exits while preserving every ruled destination.',
        'corridor':'Resolve ground beyond evidenced branch and strip extents. Keep separate reach owners and any re-entry.',
        'coarse':'Confirm a receiving route beyond the archived graph by current evidence.',
        'water':'Identify the actual outlet and receiving water at or beyond the mapped coast/lake contact.',
        'inland':'Identify an internal terminal or a downstream handoff on the named footprint.'}
    for c in contacts:
        dirs={(t['donor'],t['receiver']) for t in c['guide_transitions']}
        dirs.update((t['from_district'],t['receiver']) for t in c['physical_transitions'] if 'from_district' in t)
        c['opposite_reach_directions']=len(dirs)>1
        c['ordering_scope']='per reach; retain both directions' if len(dirs)>1 else 'bounded reach or guide only' if dirs or c['physical_transitions'] else 'no current directed build edge'
    order['noncontract_handoffs']=[]
    for eid,p in order['marked'].items():
        for down,up in zip(p['steps'],p['steps'][1:]):
            pair={up['owner'],down['owner']}
            if None in pair or not any({c['a'],c['b']}==pair for c in contacts):
                order['noncontract_handoffs'].append(dict(edge=eid,upstream=up,downstream=down))
