"""Read the signed river graph metadata and lake designs. No terrain generation."""
from pathlib import Path
import csv, json, hashlib
folder=Path(__file__).resolve().parent
source=folder.parent
def load(file):
    return json.loads((source/file).read_text(encoding='utf-8-sig'))
rows=[]
for file in ['MEGA_RIVERS','ARISCA_ULTHWAIN']:
    rel='evidence/ms27/network_r2/out/'+file+'.json'
    graph=load(rel)
    lookup={n['id']:n for n in graph['nodes']}
    for edge in graph['edges']:
        fl=edge['flow']
        row=dict(sheet=graph['sheet'],system=edge['system_id'],branch=edge['id'])
        for k in ['upstream_node','downstream_node']:
            node=lookup[fl[k]]
            port=node.get('water_contact') or {}
            row[k]=node['id']
            row[k+'_role']=node['role']
            row[k+'_body']=port.get('water_body','')
            row[k+'_partition']=port.get('partition_lake_id','')
        row['reversed_vs_geometry']=int(fl['upstream_node']!=edge['from_node'])
        row['source_file']=rel
        row['source_sha256']=hashlib.sha256((source/rel).read_bytes()).hexdigest()
        rows.append(row)
assert len(set((r['sheet'],r['branch']) for r in rows))==len(rows)==31
with (folder/'WATER-BRANCHES.csv').open('w',encoding='utf-8',newline='') as h:
    output=csv.DictWriter(h,fieldnames=list(rows[0]));output.writeheader(); output.writerows(rows)
for sheet in ('lp','arisca_ulthwain'):
    sub=[r for r in rows if r['sheet']==sheet]
    print(sheet,len({r['system'] for r in sub}),len(sub),sum(r['reversed_vs_geometry'] for r in sub))
lakes=load('profiles/lp_d109_water_and_high_plains_v1.json')['lakes']
a=sum(x['area_km2'] for x in lakes.values())
print(a,a*400,8*a*400/1e9)
