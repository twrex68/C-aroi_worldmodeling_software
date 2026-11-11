"""Bind retained catalogue evidence to fresh sample acquisitions."""
from pathlib import Path
import json,math,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
OUT=B/'district_extra_cog_plan_20261110/out';OUT.mkdir();OUT.with_name('work').mkdir()
rows=read(B/'district_inventory_20261110/out/INVENTORY.json')['rows'];assets={};providers={};missing=[]
def payload(ident):
    for campaign in ['district_quota_retry_metadata_20261110','district_followup_metadata_20261110']:
        p=B/campaign/'out'/ident
        if (p/'manifest.json').exists() and read(p/'manifest.json').get('download_complete'):
            return read(p/(ident+'_https/response.bin'))
    return None
canada=payload('canada_hrdem_2m');assert not any(l['rel']=='next' for l in canada['links'])
canada_ids=set(read(B/'district_canada_cog_20261110/RUN_PLAN.json')['ids'])
us_ids={'texas_blackland','north_cascades','sierra_western_slope','puerto_rico_karst','marthas_vineyard','afognak'}
ahn=ET.fromstring((B/'district_europe_metadata_20261110/out/ahn_atom/ahn_atom_https/response.bin').read_bytes());ns={'a':'http://www.w3.org/2005/Atom'}
for r in rows:
    ident=r['id'];p=r['provider'].split()[0];lat,lon=r['centre_latlon'];h=(r['approved_half_km'] or (40 if r['bank'].startswith('small-') else 20))*1.3
    bbox=[lon-h/(111.32*math.cos(math.radians(lat))),lat-h/111.1,lon+h/(111.32*math.cos(math.radians(lat))),lat+h/111.1]
    def hit(bb):return bb[0]<bbox[2] and bb[2]>bbox[0] and bb[1]<bbox[3] and bb[3]>bbox[1]
    if ident in us_ids:
        c=payload(ident)
        if not c:missing.append(ident);continue
        assert not c.get('error') and not c.get('exceededTransferLimit')
        fine=[f['attributes'] for f in c['features'] if f['attributes'].get('DEM_Type')==1 and 0<float(f['attributes'].get('LowPS',999))<25 and str(f['attributes'].get('URL','')).startswith('https://')]
        seamless=[f for f in fine if '/13/TIFF/' in f['URL']];chosen=seamless or fine
        assets[ident]=[dict(url=f['URL'],catalogue_attributes=f) for f in sorted(chosen,key=lambda f:(f['LowPS'],f['OBJECTID']))];providers[ident]='USGS 3DEP, documented native support retained'
    elif p in ('NPI','LMI'):
        c=payload(ident)
        if not c:missing.append(ident);continue
        assert not any(l['rel']=='next' for l in c['links'])
        assets[ident]=[dict(url=f['assets']['dem']['href'],stac_id=f['id'],stac_properties={k:v for k,v in f['properties'].items() if k not in ('pgc:component_list','pgc:pairname_ids')}) for f in c['features']]
        providers[ident]='PGC ArcticDEM v4.1 2 m DSM; alternative to roster national DTM, qualification pending'
    elif ident in canada_ids:
        assets[ident]=[dict(url=f['assets']['dtm']['href'],stac_id=f['id'],stac_properties=f['properties']) for f in canada['features'] if hit(f['bbox'])]
        providers[ident]='NRCan HRDEM 2 m lidar mosaic; separate from prior 1 m samples'
    elif p=='AHN':
        assets[ident]=[dict(url=l.attrib['href'],published_whole_file_bytes=int(l.attrib['length']),catalogue_bbox=l.attrib['bbox']) for l in ahn.findall('.//a:link',ns) if l.get('type')=='image/tiff' and l.get('bbox') and hit(list(map(float,l.attrib['bbox'].split())))];providers[ident]='Rijkswaterstaat AHN 0.5 m DTM via official PDOK COG catalogue'
plan=dict(campaign='ChatGPT/world_model/evidence/LP_R04_20261025/district_extra_cog_20261110',worker_seconds=1800,ids=[i for i,a in assets.items() if a],assets=assets,actual_providers=providers,missing_metadata=missing)
(OUT/'PLAN.json').write_text(json.dumps(plan,indent=2),encoding='utf-8')
