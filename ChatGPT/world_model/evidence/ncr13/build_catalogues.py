"""Materialize authored roster proposals; no source admission or raster access."""
from pathlib import Path
import argparse, json, hashlib, traceback, sys
from collections import Counter

def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

THUMBS={
 'D02-front':['pallars_prepyrenees','bauges','canterbury_foothills','wyoming_overthrust'],
 'D02-hinterland':['maladeta_posets','arthurs_pass','si_awatere','glarus_todi'],
 'D05':['western_cascades','ni_raukumara','napf_upland','scotland_southern_uplands'],
 'D06':['guadix_glacis','big_hole','maniototo','ruby_humboldt'],
 'D07':['ni_taupo_plateau','iceland_odadahraun','iceland_south_lowland','san_luis_rift'],
 'D08':['flat_tops','westfjords_plateau','llano_estacado','grand_mesa'],
 'D11':['canterbury_foothills','guadix_glacis','big_hole','mackenzie_basin'],
 'D13':['saaremaa','florida_flatwoods','victoria_wollaston_lowland','saimaa_lowlands'],
 'D16':['blue_hill_bay','ns_eastern_shore','san_juan_islands','froya_hitra'],
 'D17-mouth':['pamlico_albemarle','texas_coastal_prairie','wallum_wide_bay','waikato_mouth'],
 'D17-lake':['gallocanta','georgian_bay','ni_taupo_plateau','lake_neuchatel']}
ROLES={
 'D02-front':('Mapped frontal fold/thrust ridges','foreland plain and internal mountains'),
 'D02-hinterland':('Mapped internal collision ridges and valleys','front, alpine ice and lowlands'),
 'D05':('Rounded crowns and dissected hillslopes','sharp mountains, plains and scarps'),
 'D06':('Repeated extensional ranges plus intervening fill','single rifts, fans and compressional ranges'),
 'D07':('Mapped rift floor, fault flanks and shoulders','volcanoes, external plateau and water'),
 'D08':('Plateau interior, mapped rim and escarpment','deep canyons, coastal plain and alpine peaks'),
 'D11':('Mapped depositional fan surfaces from apex to toe','bedrock catchment and receiving floodplain'),
 'D13':('Low-relief dry land and independently mapped natural lakes','rivers, marsh, higher uplands and reservoirs'),
 'D16':('Persistent rocky coastal land and rock islands','sand, marsh, deep fjords and offshore water'),
 'D17-mouth':('Dry depositional mouth/estuary plain','upstream floodplain, dunes and receiving water'),
 'D17-lake':('Dry low lake-margin plain and mapped shore terraces','open water, uplands and tributary plains')}

def main():
    ap=argparse.ArgumentParser()
    for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args();a.work.mkdir();a.out.mkdir()
    sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)))
    base=a.root/'ChatGPT/world_model/evidence/ncr13'
    ctl=read(base/'CONTROL.json');seeds=read(base/'CANDIDATE_SEEDS.json')['banks'];sources=read(base/'RESEARCH_SOURCES.json')
    metadata=read(base/'preflight_r1/out/RETAINED_METADATA.json')
    old={r['id']:r for r in metadata['rows']}
    used=Counter(c['id'] for rows in seeds.values() for c in rows)
    cats=[];grids={};summaries=[]
    for bank,rows in seeds.items():
        sp=base/'signatures'/bank/'SIGNATURE.md'
        assert sha(sp)==ctl['accepted_signatures'][bank]['signature_sha256']
        assert 15<=len(rows)<=20 and len({r['id'] for r in rows})==len(rows)
        candidates=[]
        for n,c in enumerate(rows,1):
            r=old.get(c['id']);rr=(r or {}).get('retained') or {};numeric=rr.get('grid_exists') is True
            native=(r or {}).get('roster_row',{})
            key=('USGS' if c['country']=='USA' else 'LINZ' if c['country']=='New Zealand' else 'SWISS' if c['country']=='Switzerland' else 'NLS' if c['country']=='Finland' else 'COP')
            provider=sources['providers'][key]
            provider_name=r['provider'] if r else provider[0]
            status={'P':'preferred','R':'reserve','G':'gap','X':'reject'}[c['status']]
            # Proposed squares do not overwrite approved old windows or claim new coverage.
            half=(r or {}).get('approved_half_km')
            change=('Existing '+str(2*half)+' km study; proposed 50 km square is a separate unapproved footprint' if half and half!=25 else 'Existing 50 km centre/nominal width retained; geodesic proposal still requires exact registration' if half else 'New explicitly proposed 50 km study; no approved matching footprint')
            inherited={k:v for k,v in native.items() if k in ('DTM/DSM','native','CRS / datum','licence','access risk','provider / lineage')}
            access='retained numeric grid, unqualified' if numeric else ('retained metadata/tile groups only' if rr else 'catalogue route only; exact footprint untested')
            fit=0 if status=='reject' else (2 if numeric or c['evidence'] not in ('Geomorpho','HydroLAKES','Shore','Delta') else 1)
            support=2 if numeric else 1
            short=('retained' if numeric else 'tile/meta' if rr else 'catalogue')
            row=dict(candidate_id=c['id'],bank_id=bank,number=n,name=c['name'],country=c['country'],continent=c['continent'],parent_region=c['parent'],physical_landscape_identity=c['id'],
                centre_latlon=[c['lat'],c['lon']],study_width_km=50,context_width_km=65,gross_area_km2=2500,gross_area_basis='nominal square; ellipsoidal area measured in screening',eligible_area_km2=None,
                geometry_basis='WGS84 ellipsoidal AEQD centered square; true north at centre; densified geodesic outlines pending screen',
                provider=provider_name,provider_route=key,provider_short=(provider_name.split(' (')[0])[:20],
                product=provider[2] if not r else 'Retained product identified in linked readback; exact lineage still unqualified',version='not pinned for future acquisition',catalogue_url=provider[1],
                catalogue_url_scope='prospective route or fallback, not proof of the retained provider identity',
                native_spacing_m=None,effective_spacing_m=None,native_support_description=provider[3] if not r else inherited.get('native','unknown'),
                surface_type=provider[5] if not r else inherited.get('DTM/DSM','unknown'),crs='unknown for future tiles',vertical_datum='unknown for future tiles',acquisition_date='unknown for proposed footprint',
                licence=provider[4] if not r else inherited.get('licence','unknown'),access_protocol='retained local readback plus future provider-specific catalogue request',
                access_status=access,access_evidence_date='2026-11-13',retained_id=c['id'] if r else None,retained_evidence=rr or None,inherited_roster_metadata=inherited,
                proposed_status=status,signature_fit_reason=c['reason'],claim_level='ordinal proposal; exact core and mechanism unverified',
                core_context_rule={'core':ROLES[bank][0],'context':ROLES[bank][1],'delineated':False,'uncertainty_band_m':None},neighbors=ROLES[bank][1],
                limitations=['No new eligible area or qualified example','Water, works, canopy, ice and role masks unresolved','Geographic-region suggestion is an inference; verify exact local geology/shore geometry before acquisition',c['reason']],
                imagery={'status':'not inspected in this round','product':'dated provider orthophoto or Sentinel/Landsat to select later','date':None},
                evidence_ids=[c['evidence'],'Geomorpho','HydroBASINS']+(['HydroLAKES'] if bank in ('D13','D17-lake') else []),
                source_references_path='ChatGPT/world_model/evidence/ncr13/RESEARCH_SOURCES.json',
                scores={k:dict(value=v,reason=why) for k,v,why in [('fit',fit,c['reason']),('support',support,'saved unqualified numeric context' if numeric else 'product route without exact eligible support'),('access',2 if numeric else 1,access),('diversity',2,'distinct proposed regional identity; common parent sensitivity still applies')]},
                footprint_change_from_retained=change,cross_category_reuse=bool(r),reuse_original_bank=(r or {}).get('bank'),cross_current_bank_entries=used[c['id']],
                stage4_checks=['approve roster and exact footprint','verify local geology/landform identity','pin item licence, dates, CRS and vertical datum','effective support <=50 m and uncertainty qualification','dated imagery and works/water/canopy/ice exclusions','map core/context roles with complete stencils','eligible sample 1000-5000 km2, bank >=10000 km2, regional independence and continents','no-copy envelope and novelty gate remain separate'],
                plate_label=c['name'],plate_reason=c['reason'],plate_access=short)
            if c['id']=='wallum_wide_bay':row['limitations'].append('Old readback reports -9999 with no nodata: sentinel hold; no numeric grid screened here')
            if c['country'] in ('France','UK','Poland','Japan') or 'France' in c['country']:row['limitations'].append('Historical provider failures are not cleared by a catalogue entry. A retained local grid proves only its own recorded request.')
            if key=='COP':row['alternative_requestable_source']='NASADEM HGT001 via Earthdata where latitude coverage permits; vegetation-aware qualification required; no order placed'
            candidates.append(row)
            if c['id'] in THUMBS[bank] and numeric:
                grids[c['id']]=dict(retained_id=c['id'],grid=rr['grid'],grid_sha256=rr['grid_sha256'],readback_path=rr['path'],readback_sha256=rr['sha256'])
        preferred=[c for c in candidates if c['proposed_status']=='preferred']
        assert 7<=len(preferred)<=15,(bank,len(preferred))
        summary=dict(bank_id=bank,total_candidates=len(candidates),preferred_count=len(preferred),qualified_count=0,eligible_area_km2=None,
          preferred_continents=dict(Counter(c['continent'] for c in preferred)),preferred_providers=dict(Counter(c['provider'] for c in preferred)),
          preferred_parent_regions=dict(Counter(c['parent_region'] for c in preferred)),parent_collapsed_count=len({c['parent_region'] for c in preferred}),
          qualified_area_km2=0,preferred_nominal_gross_km2=2500*len(preferred),T6_invoked=False,
          warning='Preferred means first acquisition/qualification proposal, not accepted or qualified. Gross area includes unknown water/works and never satisfies eligible-area law.')
        folder=a.out/'catalogue'/bank
        cat=dict(schema='ncr13-longlist-v1',bank_id=bank,signature_sha256=sha(sp),screening_only=True,summary=summary,thumbnails=THUMBS[bank],candidates=candidates)
        save(folder/'LONG_LIST.json',cat)
        (folder/'CATALOGUE_NOTES.md').write_text('# '+bank+' proposed roster\n\n'+summary['warning']+'\n\n15 regional leads, '+str(len(preferred))+' preferred. Parent-collapse sensitivity leaves '+str(summary['parent_collapsed_count'])+' proposed parent groups. No complete bank is claimed. Shared parents and cross-category reuse are explicit. Candidate scores are ordinal evidence rankings, not error weights.\n\nAll named new squares are regional hypotheses, including where only global discovery metadata exists. Exact landform/structural maps, dated imagery, eligible areas and access remain Stage 4 gates. No T6 shortage exception is supported by this initial search. France/England/Poland/Japan historical failures remain scoped to their actual requests. NASADEM and Copernicus alternatives are not EarthDEM access.\n\nCore: '+ROLES[bank][0]+'. Context: '+ROLES[bank][1]+'. No mask has been drawn.\n',encoding='utf-8')
        save(folder/'SEARCH_LOG.json',dict(date='2026-11-13',routes=['retained inventory/readback metadata','primary regional studies and provider catalogues','Geomorpho90m/HydroBASINS/HydroLAKES product metadata'],
          exact_global_layer_extraction=False,continents_considered=sorted({c['continent'] for c in candidates}),sources=sorted({e for c in candidates for e in c['evidence_ids']}),
          unresolved='Catalogue metadata identifies routes, not coverage; no absence of open DTM has been proved. Exact candidate geology and imagery remain pending.',T6_invoked=False,register_updated=False))
        save(folder/'PAYLOAD_PROPOSAL.json',dict(bank_id=bank,new_dem_download_bytes=0,reuse_retained=True,thumbnails=THUMBS[bank],unavailable_panel_policy='show catalogue-only panel when no verified saved grid exists; no synthetic replacement'))
        cats.append(dict(path=(folder/'LONG_LIST.json').relative_to(a.root).as_posix(),sha256=sha(folder/'LONG_LIST.json')));summaries.append(summary)
    save(a.out/'SCREEN_PLAN.json',dict(screening_only=True,download_bytes=0,control_path='ChatGPT/world_model/evidence/ncr13/CONTROL.json',signature_hashes={b:v['signature_sha256'] for b,v in ctl['accepted_signatures'].items()},items=list(grids.values()),catalogues=cats))
    save(a.out/'CATALOGUE_SUMMARY.json',dict(banks=summaries,total_entries=sum(x['total_candidates'] for x in summaries),unique_retained_grids=len(grids),unique_proposed_regions=len(used),fine_acquisition=False))
    assert not any('\u2014' in p.read_text(encoding='utf-8') for p in a.out.rglob('*.json'))

if __name__=='__main__':main()
