"""Use the public portal's documented POST search on approved Scottish windows.
POST here is a read-only catalogue search, matching the retained application JS.
Transport preserves the verified native curl client's HTTPS and response bounds.
"""
from pathlib import Path
import json,math,subprocess,shutil,time,hashlib,traceback
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
OUT=B/'district_scotland_metadata_20261110/out';OUT.mkdir();WORK=OUT.with_name('work');WORK.mkdir()
collections=read(B/'district_europe_followup_20261110/out/scotland_collections/scotland_collections_https/response.bin')['result']
names=[r['name'] for r in collections if r['name'].endswith('/dtm')]
exe=shutil.which('curl.exe');assert exe and b'Schannel' in subprocess.check_output([exe,'--version'])
rows=[r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows'] if r['provider'].startswith('SCOT')]
deadline=time.monotonic()+850;results=[]
for row in rows:
    ident=row['id'];lat,lon=row['centre_latlon'];h=(row['approved_half_km'] or (40 if row['bank'].startswith('small-') else 20))*1.3
    w,e=lon-h/(111.32*math.cos(math.radians(lat))),lon+h/(111.32*math.cos(math.radians(lat)));s,n=lat-h/111.1,lat+h/111.1
    wkt=f'POLYGON(({w} {s},{e} {s},{e} {n},{w} {n},{w} {s}))';record=dict(id=ident,bank=row['bank'],pages=[])
    try:
        for page in range(8):
            if time.monotonic()+45>deadline:raise TimeoutError('Metadata allocation elapsed')
            request=dict(collections=names,footprint=wkt,spatialop='intersects',offset=page*1000,limit=1000)
            stem=f'{ident}_{page}';body=OUT/(stem+'.request.json');body.write_text(json.dumps(request),encoding='utf-8');response=OUT/(stem+'.response.json')
            command=[exe,'--silent','--show-error','--fail-with-body','--proto','=https','--proto-redir','=https','--connect-timeout','10','--max-time','30','--max-filesize',str(16*2**20),'-H','Content-Type: application/json','-H','Accept: application/json','--data-binary','@'+str(body),'--output',str(response),'--write-out','%{json}','https://api.remotesensing.data.gov.scot/search/product']
            p=subprocess.run(command,capture_output=True,timeout=35);(OUT/(stem+'.curl.json')).write_bytes(p.stdout);(WORK/(stem+'.stderr.txt')).write_bytes(p.stderr)
            stats=json.loads(p.stdout);assert p.returncode==0 and stats['ssl_verify_result']==0 and stats['http_code']==200,stats.get('errormsg')
            raw=response.read_bytes();j=json.loads(raw);assert isinstance(j['result'],list)
            record['pages'].append(dict(path=str(response.relative_to(ROOT)),sha256=hashlib.sha256(raw).hexdigest(),count=len(j['result']),query=j.get('query')))
            if len(j['result'])<1000:record['complete']=True;break
        else:record['complete']=False
    except Exception as exc:record.update(failure=str(exc),complete=False);(WORK/(ident+'_failure.txt')).write_text(traceback.format_exc(),encoding='utf-8')
    (OUT/(ident+'.READBACK.json')).write_text(json.dumps(record,indent=2),encoding='utf-8');results.append(record)
    if time.monotonic()+45>deadline:break
(OUT/'REPORT.json').write_text(json.dumps(dict(results=results,unattempted=[r['id'] for r in rows if r['id'] not in {x['id'] for x in results}],layouts=0,terrain_attempts=0),indent=2),encoding='utf-8')
