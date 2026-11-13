"""Check survey collection metadata named by retained national DEM lineage.

Whole parent-tile contributors are potential lineage, not pixel attribution to
the approved study. No elevation download or uncertainty weight is produced.
"""
import argparse,hashlib,json,time
from pathlib import Path
from urllib.parse import urlparse
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=a.root/'ChatGPT/world_model/evidence/LP_R04_20261025/district_linz_cog_20261110/out/canterbury_foothills.READBACK.json'
old=read(source);projects={}
for parent in old['source_files']:
    for link in parent['source_stac_links']:
        if link['rel']!='derived_from':continue
        u=urlparse(link['href']);assert u.scheme=='s3' and u.netloc=='nz-elevation'
        folder=u.path.rsplit('/',1)[0];url='https://nz-elevation.s3.ap-southeast-2.amazonaws.com'+folder+'/collection.json'
        projects.setdefault(url,set()).add(parent['stac_id'])
assert len(projects)==9
report=dict(passed=False,source_path=source.relative_to(a.root).as_posix(),source_sha256=sha(source),
    national_parent_tiles=len(old['source_files']),potential_survey_collections=len(projects),collections=[],
    all_parent_contributors_are_not_study_pixel_sources=True,pixel_attribution_complete=False,
    scalar_error_weights_permitted=False,qualified=False)
start=time.monotonic()
for i,(url,parents) in enumerate(sorted(projects.items())):
    row=dict(url=url,parent_tiles=sorted(parents),status='NOT_ATTEMPTED_TIME_RESERVE')
    if time.monotonic()-start<48:
        try:
            folder=a.out/f'collection_{i}'
            with verified_windows_response(url,2500000,folder,request_seconds=5):pass
            p=folder/'response.bin';obj=read(p);assert obj['type']=='Collection'
            row.update(status='RETAINED',path=p.relative_to(a.root).as_posix(),sha256=sha(p),bytes=p.stat().st_size,
                id=obj['id'],title=obj.get('title'),description=obj.get('description'),license=obj.get('license'),
                extent=obj.get('extent'),providers=obj.get('providers'),summaries=obj.get('summaries'),
                non_item_links=[r for r in obj.get('links',[]) if r.get('rel')!='item'])
        except Exception as exc:row.update(status='FAILED',failure=f'{type(exc).__name__}: {exc}')
    report['collections'].append(row)
    (a.out/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
# Independent saved-byte readback, never interpretation of provider uncertainty.
for r in report['collections']:
    if r['status']=='RETAINED':
        p=a.root/r['path'];assert sha(p)==r['sha256'] and p.stat().st_size==r['bytes']
        obj=read(p);assert obj['id']==r['id'] and obj.get('description')==r['description']
report.update(passed=True,seconds=time.monotonic()-start,retained_collections=sum(r['status']=='RETAINED' for r in report['collections']))
(a.out/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
