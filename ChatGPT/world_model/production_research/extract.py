import csv,json,hashlib,collections,math
from pathlib import Path
p=Path('..')
src={}
def data(f):
 b=(p/f).read_bytes()
 src[f]=hashlib.sha256(b).hexdigest()
 return json.loads(b) if f.endswith('.json') else list(csv.DictReader(b.decode('utf-8-sig').splitlines(keepends=True)))
ledger=data('obligations/records/out/LEDGER.csv')
reg=data('obligations/REGISTRY.csv')
w=data('evidence/wh27/measure_r1/out/WORK_WINDOWS.json')['windows']
capacity=data('evidence/wh27/measure_r1/out/CAPACITY.json')
t='evidence/t00306/review_r2/out/'
rows,contacts,o=[data(t+f+'.json') for f in ['ROWS','CONTACTS','ORDER']]
lookup={v['id']:v for v in rows}
assert len(ledger)==len(lookup)==105 and set(lookup)=={a['instance'] for a in ledger}
assert len(w)==len(set(v['block'] for v in w))==3849
assert len(contacts)==len({v['id'] for v in contacts})==111
assert all(set(a['contracts'])=={b['id'] for b in contacts if a['id'] in (b['a'],b['b'])} for a in rows)
assert not any(a['whole_district_ready'] for a in rows)
def nsum(x):return sum(b['land_km2'] for b in x)
def ns(x):return len([a for a in w if a['instance']==x])
assert abs(nsum(w)-capacity['land']['area_km2'])<1e-5
assert ns(None)==723
assert sum(a['native_land_cells'] for a in w if not a['instance'])==841434
def join(x):return ' · '.join(map(str,x))
def count(v):return len({a['donor'] for a in v['guide_transitions']})>1
print(sum(map(count,contacts)))
sheets={}
def add(name,title,headers,width,content):
 assert all(len(x)==len(width)==len(headers) for x in content)
 sheets[name]=[title,headers,width,content]
recipe={'D01':'Massif, valley and ice history','D02':'Collision face or hinterland','D03':'Cordillera and conditional arc','D04':'Structural trellis if verified','D05':'Soil and dissected hills','D06':'Fault blocks and basin fill','D07':'Rift, rim and lake chain','D08':'Cap, scarp and incision','D09':'Plain mixture and named overlays','D11':'Piedmont and fans','D12':'Intermontane floor','D13':'Lake-rich lowland and divides','D14':'Highland lake basin','D15':'Fjord, sill and backland','D16':'Rocky shoreline and islands','D17':'Lake margin or receiving mouth'}
detail=[]
for k,v in recipe.items():
 a=[b for b in w if b['class_id']==k];b=[e for e in ledger if e['class']==k]
 detail.append([k,v,len(b),sum(float(i['land_km2']) for i in b),len(a),round(nsum(a),3),round(nsum(a)*400),round(nsum(a)*400*8/1e9,4)])
a=[b for b in w if not b['instance']]
detail.append(['io28','Mixed district or island dispatch',0,0,len(a),round(nsum(a),3),round(nsum(a)*400),round(nsum(a)*400*8/1e9,4)])
add('Classes','Scope by classifier   /   LP only, zero denotes absence from block ledger',['Code','Proposed process','Instances','Ledger km²','Dry windows','Dry km²','50 m estimate','64-bit GB'],[90,280,95,120,120,138,150,100],detail)
add('Instances','105 LP instances   /   T003 status and pre-correction dry footprint',['ID','Class','Proposed process','Dry blocks','Dry km²','Ledger km²','Water','Neighbours','Local witness','Remaining decision','Subtype record'],[110,80,225,100,124,125,155,270,280,355,180],[[a['instance'],a['class'],recipe[a['class']],ns(a['instance']),round(nsum(b for b in w if b['instance']==a['instance']),3),float(a['land_km2']),a['water_contact'],a['neighbours'] or 'None',join(o['first_physical'].get(a['instance'],[])) or 'No direct T003 outlet',join(i['question'] for i in lookup[a['instance']]['decisions']),lookup[a['instance']]['subtype_status']] for a in ledger])
add('Contacts','111 mapped contacts   /   historical face counts, not final ports',['ID','Side A','Side B','Relationship','Faces','Channel','Ridge','Pass','Lake','Guide both ways','Guide edges'],[145,107,107,410,78,82,74,68,70,145,310],[[a['id'],a['a'],a['b'],a['relationship'],a['crossings']['n_faces'],*[a['crossings'][k]['n'] for k in ['channel','ridge','authored_pass','lake_contact']], 'Yes' if count(a) else 'No',join(b['edge'] for b in a['guide_transitions'])] for a in contacts])
steps=sorted([[b['level'],b['id'],b['owner'],join(b['depends_on']),v['system'],v['source'],v['receiver'],v['receiver_role'],str(v['water_body']),str(b['entry_block'])] for k,v in o['marked'].items() for b in v['steps']])
assert len(steps)==60 and len(o['marked'])==19
add('Reaches','Marked reaches   /   downstream dependencies precede their donors',['Level','Segment','Writer','Needs','System','From','To','Role','Water','Entry block'],[75,155,160,310,100,155,155,140,130,105],steps)
add('Windows','Native dry footprint   /   io28 means use physical masks, not one district per block',['Block','Block instance','Class','Native dry','Dry km²','50 m estimate','Rows and columns'],[95,148,91,115,125,148,240],[[a['block'],a['instance'] or 'io28 masks',a['class_id'] or 'Mixed',a['native_land_cells'],round(a['land_km2'],4),round(a['estimated_fine_cells']),str(a['bbox_yx'])] for a in w])
add('Rulings','Registry snapshot   /   use obligation ID for joins, check later decisions before binding',['Obligation','Sheet keys','Status','Evidence status','Place','Decision','Source','Line'],[248,205,168,190,310,650,270,85],[[a[k] for k in ['obligation_id','sheets','status','carrier','place','decision','source_file','source_line']] for a in reg])
assert len(reg)==454 and sum(a['status']=='CURRENT' for a in reg)==403
cost=[]
for k in ['co28','ct28','is28','cj30','nj30','lh37','ph37','rf47','fr02','wa33','t002s06','c01111','st28']:
 for f in sorted((p/'evidence'/k).glob('*.result.json')):
  a=data(f.relative_to(p).as_posix())
  cost.append([k,f.name,a['exit_code'],round(a['elapsed_seconds'],6),a['logical_output_bytes']])
add('Receipts','Historical costs   /   elapsed owner seconds include failures and checks',['Series','Receipt','Exit','Seconds','Logical bytes'],[112,360,82,126,155],cost)
add('Sources','Source fingerprints   /   paths from ChatGPT/world_model',['File','SHA-256'],[490,630],list(map(list,src.items())))
Path('sheets.json').write_text(json.dumps(sheets),encoding='utf8')
print([(k,len(z[-1])) for k,z in sheets.items()])
print([(k,sum(a[3] for a in cost if a[0]==k)) for k in ['co28','ct28','is28','cj30','nj30','lh37','ph37','rf47','fr02','wa33','t002s06','c01111','st28']])
print('peak',max(len(a['decision']) for a in reg))
print(sorted([(round(nsum(b for b in w if b['instance']==a['instance'])),a['instance']) for a in ledger],reverse=True)[:8])
if Path("WATER-BRANCHES.csv").exists():
 a=list(csv.reader(open('WATER-BRANCHES.csv',encoding='utf-8-sig')))
 assert len(a)==32 and sum(int(v[11]) for v in a[1:])==16
 add('Flow','Flow direction from the marked graph   /   1 means reverse drawing order',a[0],[150,100,125,150,190,185,200,165,205,200,225,200,390,625],a[1:])
Path('sheets.json').write_text(json.dumps(sheets),encoding='utf8')

bl=data('evidence/pa27/accept_r1/out/ACCEPTED.json')['blocks']
assert len(bl)==225 and sum(x['ordinary_cells'] for x in bl)==1559200 and sum(x['excluded_plain_cells'] for x in bl)==232260
add('PlainMasks','D-115 reviewed placements   /   assignment is distinct from finished terrain',['Block','Instance','Treatment','Native dry plain','Ordinary','Governed','Specific exclusions','Decision'],[90,108,112,132,96,112,315,500],[[x['id'],x['district'],x['treatment'],x['dry_plain_cells'],x['ordinary_cells'],x['excluded_plain_cells'],join(str(k)+' '+str(v) for k,v in x['exclusions'].items()),x['accepted_text']] for x in bl])
sheets['Sources'][3]=list(map(list,src.items()))
Path('sheets.json').write_text(json.dumps(sheets),encoding='utf8')

cp=data('evidence/rr46/final_r1/out/VERIFIED.json')
assert cp['dry_samples']==485628878 and cp['verified_fjord_squares']==855
add('Coverage','RR46 checkpoint   /   recorded coverage, not visual acceptance',['Measure','Value','Interpretation'],[237,185,545],[
 ['Distinct dry km²',cp['dry_area_km2'],'Regional masks. Compare to original native dry land only.'],
 ['Dry positions',cp['dry_samples'],'Do not derive exact count from nominal grid spacing.'],
 ['Blocks with coverage',cp['blocks'],'Partial blocks are included.'],
 ['Dry percentage points',cp['percent'],'Original dry denominator. Excludes overlapping fjord charts.'],
 ['Fjord squares',cp['verified_fjord_squares'],'Independent count. No area added.'],
 ['Catalog products',cp['products'],'Overlapping products include ancillary fields and restarts.'],
 ['Whole plate complete','No','Revalidate current registry and external catalog.'],
 ['Catalog',cp['index'],'Historical external location. See evidence/rr46/final_r1/out/VERIFIED.json.']])
sheets['Sources'][3]=list(map(list,src.items()))
Path('sheets.json').write_text(json.dumps(sheets),encoding='utf8')

