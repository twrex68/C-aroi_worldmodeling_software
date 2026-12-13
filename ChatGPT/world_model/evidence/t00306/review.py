"""Order documented receiving reaches. Published block ownership is a lookup on signed records."""
import argparse
import math
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path
from world_model.harness.order_release import D
from world_model.harness.replay_release import REPO, MODEL, read, digest, require
from world_model.safe_io import write_new_json

EV=MODEL/'evidence'
FILES={
 'frontages':EV/'dl29/verify_r2/out/VERIFIED.json','divergence':EV/'mr27/divides_r3/out/DIVIDE_CHECK.json',
 'coastal_catchments':EV/'is28/check_r6/out/READY.json','bank':EV/'ro28/check_r2/out/BANK_CONTROLS.json',
 'corprey':EV/'ac21/verify_r1/out/VERIFY.json','current_falls':MODEL/'profiles/carrand_system_contract_v23.json',
 'ledger':MODEL/'obligations/records/out/LEDGER.json','blocks':EV/'pc27/current_r1/out/BLOCK_BINDINGS.json',
 'block_check':EV/'pc27/entry_r1/out/ENTRY_CHECK.json','original_blocks':EV/'bd27/check_r2/out/CHECK_BLOCKS.json',
 'network':EV/'ms27/network_r2/out/MEGA_RIVERS.json','network_check':EV/'mr27/bindings_r3/out/RIVER_BINDINGS.json',
 'topology':EV/'mr27/topology_r1/out/NETWORK_READBACK.json','registry':MODEL/'obligations/REGISTRY.json',
 'phase4_source':EV/'mj21/bind_r1/out/BINDING.json','seam':EV/'jn21/verify_r1/out/VERIFY.json',
 'coast_contact':EV/'mp22/map_r6/out/CONTACT.json','coast_check':EV/'cb23/check_r4/out/FINAL.json',
 'island':EV/'sh21/check_r3/out/ROUTES.json','passage':EV/'mp22/check_r3/out/READBACK.json',
 'p7':EV/'bc27/coast_r1/out/P7.json','p9':EV/'pi27/read_r2/out/READBACK.json','p11':EV/'bc27/rough_r2/out/ROUGH.json',
 'basin_screen':EV/'bc27/extend_r1/out/EXTENDED.json','lake_grades':EV/'hv27/grades_r1/out/GRADES.json',
 'lake_levels':EV/'ro28/check_r2/out/CHECK.json','dispatch':EV/'t002s06/verify_r1/out/READBACK.json',
 'tile_index':EV/'t00205/INDEX.json','tile_bundle':EV/'t002r06/bind_r2/out/BOUND.json',
 'tile_check':EV/'tt27/check_r1/out/CHECK.json','lookups':D/'LOOKUPS.json','ink_ruling':MODEL/'obligations/records/lp_mega_rivers_20261127/RULING.md'}

def course_runs(coords, owners):
    """Sample the registered polyline at every block boundary, retaining gaps and multiple visits."""
    runs=[]
    for (y,x),(v,u) in pairwise(coords):
        cuts={0.,1.}
        for a,b in ((y,v),(x,u)):
            if a!=b:
                low,high=sorted((a,b))
                for k in range(math.floor((low+.5)/96)+1,math.ceil((high+.5)/96)):
                    cuts.add((k*96-.5-a)/(b-a))
        for lo,hi in pairwise(sorted(cuts)):
            t=(lo+hi)/2
            yy,xx=y+(v-y)*t,x+(u-x)*t
            by,bx=math.floor((yy+.5)/96),math.floor((xx+.5)/96)
            owner=owners.get((by,bx))
            if not runs or runs[-1]['owner']!=owner:
                runs.append(dict(owner=owner,entry_block=[by,bx],entry_yx=[round(y+(v-y)*lo,4),round(x+(u-x)*lo,4)]))
    return runs

def run(root,out):
    s={k:read(p) for k,p in FILES.items() if p.suffix=='.json'}
    ledger=s['ledger']
    blocks=s['blocks']
    require(digest(FILES['ledger'])=='d8f80856ff26abe93789d5bf4c1ced2036d54035b42073adc916f7942b66ace1'
            and digest(FILES['blocks'])==s['block_check']['table_sha256']
            and digest(FILES['network'])==s['network_check']['source']['sha256'],'Frozen input changed')
    contracts_path=root/ledger['inputs']['contracts']['path']
    graph_spec=s['phase4_source']['sources']['graph']
    graph_path=Path(graph_spec['path'])
    require(digest(contracts_path)==ledger['inputs']['contracts']['sha256'] and digest(graph_path)==graph_spec['sha256'],'Contract or graph changed')
    graph=read(graph_path)
    blocks_by_id=defaultdict(list)
    owners={}
    for values in blocks['rows']:
        b=dict(zip(blocks['columns'],values,strict=True))
        owners[b['block_y'],b['block_x']]=b['instance']
        blocks_by_id[b['instance']].append(b)
    def at(yx):
        return owners.get(tuple(math.floor((v+.5)/96) for v in yx))
    contracts={}; pairs={}
    for c in read(contracts_path)['contracts']:
        if c['sheet']!='lp':continue
        key=c['contract_id']; a,b=c['a'],c['b']
        pairs[tuple(sorted((a,b)))]=key
        contracts[key]=dict(id=key,a=a,b=b,relationship=c['physical_relationship'],crossings=c['shared_crossings'],
            priority_review=c['priority_review'],historical_graph=[],guide_transitions=[],physical_transitions=[],pilot=[],sources=['contracts','ledger'])
    rows={}
    for l in ledger['instances']:
        i=l['instance']
        for n in l['neighbours']:
            require(pairs[tuple(sorted((i,n['neighbour'])))]==n['contract_id'],'Contract reciprocal identity differs')
        rows[i]=dict(id=i,class_id=l['class_id'],subtype_status=l['subtype_status'],contracts=[n['contract_id'] for n in l['neighbours']],
            water_contacts=l['water_contact'],basins=[],named_water_contacts=[],marked_reaches=[],coarse_reaches=[],
            physical=[],scoped_order=[],decisions=[],lookup=i)
    require(len(rows)==105 and len(contracts)==111 and sum(len(r['contracts']) for r in rows.values())==222,'Roster differs')
    for e in graph['edges']:
        runs=course_runs(e['course_yx'],owners)
        item=dict(edge=e['edge'],source=e['src'],receiver=e['dst'],kind=e['kind'],owners=[v['owner'] for v in runs],source_key='phase4')
        for i in {r['owner'] for r in runs if r['owner']}:
            rows[i]['coarse_reaches'].append(item)
        for key in e.get('contract_crossings',[]):
            if key in contracts:
                contracts[key]['historical_graph'].append(item)
    basin_controls=blocks['basin_controls']
    label_map={v['native_label']:k for k,v in basin_controls.items()}
    basin_owners=defaultdict(list)
    for i,r in rows.items():
        bcounts=Counter()
        water=Counter()
        for b in blocks_by_id[i]:
            bcounts.update(dict(b['routed_origin_labels']))
            water.update(dict(b['named_water_cells']))
        r['named_water_contacts']=[dict(name={1:'Carrand',2:'Wuran',3:'Osul',4:'Saral'}[k],bed_cells=n) for k,n in sorted(water.items())]
        for k,n in sorted(bcounts.items()):
            name=label_map[k]
            c=basin_controls[name]
            r['basins'].append(dict(code=name,origin_dry_cells=n,**c))
            basin_owners[name].append(i)
    network=s['network']; nodes={v['id']:v for v in network['nodes']}
    plans={}; marked_edges={}; upstream=defaultdict(list)
    for e in network['edges']:
        src,dst=(e['flow'][k] for k in ('upstream_node','downstream_node'))
        coords=e['native_yx'] if src==e['from_node'] else e['native_yx'][::-1]
        require(src in (e['from_node'],e['to_node']) and dst in (e['from_node'],e['to_node']) and src!=dst,'Unoriented mark')
        runs=course_runs(coords,owners)
        marked_edges[e['id']]=dict(src=src,dst=dst,system=e['system_id'],runs=runs)
        upstream[src].append(e['id'])
    outlet_edges={k:[x['edge_ids'][0] for x in v['outlets']] for k,v in network['lake_contacts'].items()}
    def edge_plan(eid):
        if eid in plans:return plans[eid]
        e=marked_edges[eid]; dst=e['dst']; node=nodes[dst]; water=node.get('water_contact') or {}
        deps=upstream[dst] or outlet_edges.get(water.get('water_body'),[])
        if not deps:require(node['role']=='coast','A marked branch has no receiver')
        ids=[edge_plan(j)['upstream_step'] for j in deps]
        previous=ids or ['water/'+water['water_body']+'/'+dst]
        level=max((plans[j]['upstream_level'] for j in deps),default=0)
        steps=[]
        for number,rr in enumerate(reversed(e['runs']),1):
            level+=1
            sid=eid+'/'+str(number)
            step=dict(id=sid,level=level,depends_on=previous,**rr)
            if rr['owner']:
                rows[rr['owner']]['marked_reaches'].append(dict(edge=eid,step=sid,level=level,receiver_steps=previous))
            steps.append(step);previous=[sid]
        for a,b in pairwise(e['runs']):
            if a['owner'] and b['owner']:
                key=pairs.get(tuple(sorted((a['owner'],b['owner']))))
                if key:
                    contracts[key]['guide_transitions'].append(dict(edge=eid,donor=a['owner'],receiver=b['owner'],at_yx=b['entry_yx']))
        plans[eid]=dict(system=e['system'],source= e['src'],receiver=dst,receiver_role=node['role'],water_body=water.get('water_body'),
            downstream_edges=deps,steps=steps,upstream_step=previous[0],upstream_level=level)
        return plans[eid]
    for eid in marked_edges:edge_plan(eid)
    strip=read(D/'strip_r1/out/STRIPS.json')
    first=defaultdict(list)
    for name,c in strip.items():
        if not name.endswith('_30'):continue
        for edge in c['crossings']:
            a,b=edge['donor'],edge['receiver']; item=dict(case=name[:-3],from_district=a,receiver=b,
                count=len(edge['pairs_yx']),first_pair_yx=edge['pairs_yx'][0],source_key='strips')
            rows[a]['physical'].append(item)
            if b=='marine':first[a].append(name[:-3]+' directly enters its signed 0 m marine writer')
            else:
                contracts[pairs[tuple(sorted((a,b)))] ]['physical_transitions'].append(item)
        for number,owner in enumerate(reversed(c['source_to_shore'][:-1]),1):
            rows[owner]['scoped_order'].append(dict(corridor=name[:-3],rank_from_shore=number))
    def witness(yx,rec,evidence,scope,initial=False):
        i=at(yx)
        if i:
            rows[i]['physical'].append(dict(at_yx=yx,receiver=rec,source_key=evidence,scope=scope))
            if initial:first[i].append(scope)
        return i
    for sea,v in s['island']['results'].items():
        path=v['witness']['native_path_yx']
        witness(path[-2],sea,'island',v['name']+' last dry step into '+sea+' on the C2 witness; named sea connects to Minith',True)
    coast=s['coast_contact']; k=pairs[('LP-E001','LP-E041')]
    require(s['coast_check']['passed'] and coast['terminal_counts_by_origin']['41']['ocean']==2,'Two native coastal mouths required')
    item=dict(donor='LP-E041',receiver='marine water in LP-E001',ports=2,stage_m=0,
              source_keys=['coast_contact','coast_check'],scope='bounded native post and 50 m to 250 m water handoff')
    contracts[k]['physical_transitions'].append(item);rows['LP-E041']['physical'].append(item)
    rows['LP-E001']['physical'].append(dict(role='receiving water grid for two LP-E041 ports',source_key='coast_check'))
    first['LP-E041'].append('two named D15 land exits into wet cells on the D01 side')
    seam=s['seam']
    item=dict(scope='attempt 26 fixture; eastern hinterland',current=len(seam['current_seam']),historical=len(seam['historical_seam']),
              candidate_sinks=seam['routing']['sanctioned_sinks'],source_key='seam',
              note='C2 and L8 donor groups overlap. Numerical sinks and prescribed test crossing are pilot controls.')
    contracts[pairs['LP-E008','LP-E024']]['pilot'].append(item)
    for i in ('LP-E008','LP-E024'):rows[i]['pilot_seam']=item
    for code,key,source,terminal,receiver,note in [
        ('P7','p7','upper_yx','shore_yx','southeastern bay','lower coastal approach only; the mountain source remains open'),
        ('P9','p9','source_yx','mouth_yx','eastern shore','274 eligible source cells; 704 other source cells open'),
        ('P11','p11','source_yx','shore_yx','native lake 2','lake handoff to BOTH northeast and east sea outlets')]:
        v=s[key]['cases'][-1]
        start,end=v[source],v[terminal]; src=at(start)
        for i in set(basin_owners[code]+([src] if src else [])):
            rows[i]['physical'].append(dict(code=code,source_key=key,source_yx=start,receiver_yx=end,receiver=receiver,
                          role='start block' if i==src else 'source-basin overlap only',scope=note))
        if code=='P7' and src==at(end) and src:first[src].append('P7 bounded lower reach at the bay; mountain source held')
    for shore,sea in zip(s['p11']['lake_handoff']['outlet_lake_shore_yx'],s['p11']['lake_handoff']['outlet_sea_yx'],strict=True):
        witness(shore,dict(lake=2,sea_yx=sea),'p11','lake-to-sea native outlet port; district by saved block')
    for c in contracts.values():
        tags=[name for field,name in [('physical_transitions','bounded physical'),('guide_transitions','registered river guide'),('pilot','bounded pilot'),
                                      ('historical_graph','archived graph')] if c[field]]
        c['evidence_grades']=tags or ['mapped adjacency only']
        c['sources']+=['network'] if c['guide_transitions'] else []
    batch=defaultdict(list)
    for i,r in rows.items():
        prefix= 'Complete remaining catchments' if r['physical'] or r['marked_reaches'] or r['basins'] else 'Identify receiving catchment and terminal'
        contexts=[b['code'] for b in r['basins']]; waters=r['water_contacts']
        question=prefix+' for '+i
        if contexts:question+=' around '+', '.join(contexts)+' with each authored leg preserved'
        elif waters:question+=' at mapped '+', '.join(waters)+' contacts'
        elif r['contracts']:question+=' across or within its '+str(len(r['contracts']))+' mapped borders'
        else:question+=' on its isolated footprint'
        group=('basin' if contexts else 'corridor' if r['physical'] or r['marked_reaches'] else
               'coarse' if r['coarse_reaches'] else 'water' if waters else 'inland')
        r['decisions']=[dict(id='ROUTE-'+i,group=group,question=question)];batch[group].append(i)
        r['direct_physical_frontier']=first.get(i,[])
    sources={k:dict(path=p.relative_to(REPO).as_posix(),sha256=digest(p)) for k,p in FILES.items()}
    sources['phase4']=graph_spec
    sources['contracts']=ledger['inputs']['contracts']
    sources['strips']=dict(path=(D/'strip_r1/out/STRIPS.json').relative_to(REPO).as_posix(),sha256=digest(D/'strip_r1/out/STRIPS.json'))
    # Publish after enriching every row and contact.
    from finish_order import finish
    from document import document
    order=dict(scope='Reach and water handoff order only. Whole districts can recur in separate catchments.',
        first_physical=dict(sorted(first.items())),whole_district_frontier=[],marked=plans,
        first_marked=sorted({s['owner'] for p in plans.values() for s in p['steps'] if s['level']==1 and s['owner']}),
        basin_source_owners=dict(basin_owners),basin_controls=basin_controls,lake_handoff=s['p11']['lake_handoff'],
        four_lake_reaches=s['lake_grades']['reaches'],strip_plans=strip,decisions=batch,sources=sources)
    row_list, contact_list=list(rows.values()), list(contracts.values())
    from coastal import coast
    coast(order,row_list,blocks,s)
    finish(order,row_list,contact_list,blocks_by_id)
    write_new_json(out/'ROWS.json',row_list)
    write_new_json(out/'CONTACTS.json',contact_list)
    write_new_json(out/'ORDER.json',order)
    document(out/'RECEIVING_ORDER.odt',order,row_list,contact_list)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args();run(a.root,a.out)
