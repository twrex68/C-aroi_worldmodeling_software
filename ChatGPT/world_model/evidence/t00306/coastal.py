"""Reconcile independently checked coastal evidence against published block ownership."""
from collections import defaultdict
from world_model.harness.replay_release import require

def coast(order,rows,blocks,s):
    by_id={r['id']:r for r in rows}
    by_block={(b[0],b[1]):b[2] for b in blocks['rows']}
    at=lambda xy:by_block.get(tuple(int(v)//blocks['block_width'] for v in xy))
    first=order['first_physical']
    def terminal(owner,desc,src,**data):
        require(owner in by_id,'Missing terminal block owner')
        by_id[owner]['physical'].append(dict(receiver='marine',source_key=src,scope=desc,**data))
        first.setdefault(owner,[]).append(desc)
    p9=s['p9']['cases'][0]
    require(at(p9['source_yx'])==at(p9['mouth_yx'])=='LP-E007' and p9['unintended_sinks']==0,'P9 evidence differs')
    terminal('LP-E007','P9 east-shore reach at 0 m in LP-4','p9',mouth_yx=p9['mouth_yx'])
    both=s['p11']['lake_handoff']
    for j,xy in enumerate(both['outlet_sea_yx']):
        trial=next(c for c in s['divergence']['cases'] if c['sheet']=='lp')
        route=next(r for r in trial['routes'] if r['contacts']['sea_shore_yx']==xy)
        terminal(at(xy),'Northeastern lake outlet '+str(j+1)+' at its verified coastal contact','divergence',
                 mouth_yx=xy,source_node=route['source'],coast_node=route['mouth'],upstream_lake_district=at(both['outlet_lake_shore_yx'][j]))
    by_id['LP-E025']['local_watersheds']=s['coastal_catchments']['summary']
    by_id['LP-E025']['bank_handoff']=dict(source_key='bank',scope='signed 24/74 dry-side waterfront stage and 0.50 m engineering clearance; fine grade open')
    require(at(s['island']['results']['Libera']['witness']['native_path_yx'][-2]) is None,'Sana Ger ledger owner differs')
    order['outside_ledger']=[dict(name='Sana Ger',island='LP-ISL-004',water='Libera',block=[59,23],
        basis='Last dry witness has no frozen block owner. Physical island remains a separate owner.',source_key='island')]
    order['marine_sheet_handoff']=dict(sheets=['lp','arisca_ulthwain'],through='Minith',waters=['Libera','Kunis'],source_key='passage',
        note='Shared wet interval; the old bed is diagnostic. Fresh shelf geometry remains held.')
    by_id['LP-E083']['physical'].append(dict(scope='D-75 authored Corprey pilot crossing',receiver='Kunis',dry_yx=[6614,5912],
        wet_yx=[6615,5911],corner_yx=[6614.5,5911.5],source_key='corprey'))
    indexed=defaultdict(dict);front=s['frontages']
    for key,n in front['dry_samples_by_block'].items():
        i=by_block[tuple(map(int,key.split('/')))];indexed[i][key]=n
    require(front['status']=='PASS' and len(front['dry_samples_by_block'])==front['verified_blocks']==79,'Frontage coverage differs')
    for i,bs in indexed.items():
        by_id[i]['historical_open_coast']=dict(blocks_dry_samples=bs,source_key='frontages',scope='previously verified local 50 m frontage, no release or new area')
    order['frontage_first']=sorted(indexed)
    order['review_frontier_union']=sorted(set(first)|set(indexed))
    for i,r in by_id.items():r['direct_physical_frontier']=first.get(i,[])
    order['archive_conflicts']=[
        dict(source='phase4',archived='lake:2 to sea:0 on one stored channel',current='Retain both marked seaward valleys of the northeastern lake.',evidence=['p11','divergence','network']),
        dict(source='phase4',archived='Carrand falls edge 14 and old absolute stage',current='Use the approved open channel and northward brackish route; current separate lake stages govern.',evidence=['lake_grades','current_falls']),
        dict(source='seam',archived='LP-E008 eastern-face prototype and coarse internal reservoirs',current='Eastern hinterland at LP-E024. Test sink labels cannot allocate production catchments.',evidence=['seam','phase4_source']),
        dict(source='coast_contact',archived='D01-to-D15 steps terminate at dry C2 sinks',current='Two D15-to-wet-D01 local outlets verified. Zero mapped fjord crossings.',evidence=['coast_check'])]
