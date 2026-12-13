"""Rehash the fully read fixed153 source bodies and complete literal transitions.

No audited imports, scientific payloads, image pixels or target execution.
"""
import collections
import hashlib
import json
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

A=Path(__file__).parent
INDEX=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/fivecontextcapture_r1/out/CEAROI_PHYS_LOG_five-context-source-reading-index_v1.json')
EXPECTED='13b31bb5bb7b58c05b849ed59a12e372b94922128e826c11430a5d12cc4a56f2'
ROOTS={'PROJECT':Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding'),'FSTORE':Path('F:/LP-terrain')}
NOTES={
'fc35':{
'arcgis':'ArcPy named-CRS VRT delivery checks and sparse exact crop samples. Display interoperability, not whole-grid morphology.',
'carve_site':'Revised795 inlet/estuary and dry valley/flanks geometric envelopes, physical smoothing and exact signed controls. Review candidate, no automatic visual acceptance or erosion simulation.',
'carve':'Complete historical body transitions add fallback station, estuary, reuse/sourcehash key, required wetshore rounding and broader wet support. Earlier baselines separately read.',
'catchment':'Strict spherical D8 signed floors/inlet; later positive exterior upland terminals distinguish new ordinary ground from preserved signed795 outlet. Exact arrays readback.',
'commit_sites':'Hash-bound visual/readback/render/raster/registry staging to group store. Requires review records, existence is not historical execution/adoption.',
'diagnosis':'Missing wet source stations, nearest wet/fixed pin differences and old steps; diagnostic, no new terrain.',
'install':'Historical coastal VRT/install variants, shelf/extent/witness coverage changed explicitly. Same protected controls, distinct measurement scope.',
'install795':'Verified signed795 dry-to-inlet route and protected inlet/F3/R13/shelf samples, published restart and stacked VRT. Geometric connection, not hydraulics.',
'name':'Reversible geographic CRS naming with exact numerical identity, publication and ArcGIS support. No terrain change.',
'readback':'Exact signed floors/banks/inlet, orphan water and old/new competing-neighbour routing distinction, adjacent faces. Geometry integrity separate from visual quality.',
'shelf_layers':'Shared validity mask covers both terrain and NoData water bands to prevent underlying coarser marine leakage. Display support and exact shelf source, not invented marine heights.',
'verify':'Full validator baselines and complete deltas distinguish original competitor gate, signed graph and terminal proof, exposed old diagonals. Source-only, no executed check.'},
'fd29':{
'canonicalcheck':'Canonical v4 exact signed source floors, reference physical grades and equal-stage connected water. Missing atlas blocks explicitly reproduced and pending, not installed.',
'check':'Strict adjacent dry graph and revised795 geography/protected water; installed atlas gaps explicitly pending. One-cell course proof, not full valley or hydraulics.',
'combinedcheck':'Cumulative v5 exact prior heights and fitted grades/width; installed-versus-reproduced pending wet regions kept distinct.',
'cross':'Competing root/shared raster centers and signed-source floor/ancestor differences; diagnostic crosswalk, no authoritative geography change.',
'crosswalk':'Exact pristine/marked/extraction registration and ink duplicate proof. Omits only duplicate drawn parents/generated descendants; independent authored children rebind and survive. Proposal/corridor refusal explicit.',
'finalcheck':'v3 exact interpolated floor, lateral bound, strict water witnesses and preserved prior arrays. Missing blocks reproduced as pending.',
'finish':'Canonical variable profile corrections and omission crosswalk; protected wet/D121 excluded. New dry forest fit with physical grade and absolute mouth bands, Float32 feasible intervals; no global physical inevitability.',
'gapcheck':'Exact gap/prior payload hash, unique dry grid, adjacent downhill/root anchors and physical grade/width envelopes. Reads actual corrected wet regions.',
'gaps':'Full-width floor candidates around held heads, protected sources and existing anchors preserved; keeps only needed legal paths and records residual held chainage. Historical r1 has local os binding defect.',
'heads':'Signed profile samples at10m represented by50m centers, protected actual water/cargo/mega-river corridors and root collisions held; unchanged centerline heights, not completed valley walls.',
'higher':'Physical equal-stage native/named/atlas water components and85m alternatives for previously held centers; unchanged prior heights, unresolved datum/conflict reasons explicit.',
'improve':'v8 three generated tertiary axes from actual parent forks, empirical Norway length bounds and bounded Dijkstra trials. Explicit v7 supersession/displacement, geometric not erosion.',
'inlet':'Revised795 short tidal inlet with new bank, four-connected native sea and fixed marine bed, positive dry grade and one outlet. D121/source controls retained; flanks separately open.',
'joint':'Whole dependent dry forest fit and reroute with original fixed nodes; height-aware frontier versus historical single chosen-tree clipping. Salvage iterations preserve qualifying prior nodes.',
'jointcheck':'v6 raw graph, exact canonical reference and allowed regrades distinct from preserved prior heights; actual wet witness components and missing atlas reproduction explicit.',
'last':'v5 attainable-height-interval forest paths, exact cumulative prior and held chainage. Historical r1 imported field shadowed later by local loop target; current station_field alias avoids defect.',
'lengthcheck':'v8 actual parent/full generated axis length and grades with empirical references. Active generated axes exempt from original lateral-width/absolute mouth envelope; other original controls checked. Pending atlas distinct.',
'repair':'v2 unchanged signed dry centers, strictly downhill same-root routes into four-connected equal-stage wet bodies; foreign winning owner allowed only with actual same-root physical witness.',
'tertiary':'v7 replaces only three procedural arms, preserves independent courses and shared actual parent path. Static least-cost expanded search and sourcegrade, explicit former candidates superseded. r5 scalar q overwrite can corrupt reported displacement.',
'tertiarycheck':'v7 full actual fork/shared/new-axis receivers, physical lengths and grades. Active generated axes exempt from original lateral/mouth envelope, missing blocks recreated explicitly pending.',
'tertiaryprobe':'Nearest actual feature/parent/root retained samples to original endpoints, height/chain range; diagnostic only.',
'topology':'Original F4/F5 red/orange ink exact-pixel Dice and translation/line comparison before independent bending. Source registration evidence, not new author ruling.',
'verify':'Independent sparse equal-stage water graph, v2 exact signed floors/prior preserved. Missing blocks reproduced explicitly, no all-installed proof.',
'verify2':'Actual validator full body, explicit file-location helper loading and same v2 independent connected-stage proof. Not imported/run in audit.'},
'fv31':{
'build':'Actual inactive F3 review surface: native sea/highland geography, authored station/fork anchors and genuine independent controls exact. Atlas role1 own-family depth-match may regrade generated bed while native marine stage remains fixed; multi-scale physical bank/control blending and required wet mask.',
'check':'Same-frame actual raster shore/submerged contour turns, straight reaches and cross-sections, exact source/control locks, allowed local regrade, open sea, corridor and dryshore correction. Observed one-window morphology metrics, not author acceptance.',
'diagnose':'Missing baseline land/bed, authored displacement, unsupported fixed wet anchors, steps and actual atlas ownership/regrade eligibility. Historical path/error-handling variants read.',
'export':'Hash-bound candidate/restart/map/paired rendering retained as inactive review-only release. Contenthash directory distinguishes current from hardcoded historical name; no activation/approval inferred.',
'fixtures':'Two synthetic charts shared physical confluence coordinates and exact control depth, corridor/endpoints, joined wet controls and dryshore regression. Version grid sizes differ; no tests executed.',
'map':'Pixel-exact two-raster common palette/frame/transsect with one native cell/display pixel, exact baseline RGB and numeric copies. Display artifact not added elevation detail.',
'ownership':'Pinned atlas63dad9d9932539 actual release hashes and role1 bed/feature read for local generator attribution; missing blocks remain unknown.',
'suite':'Thin run_contract_tests_v5 report wrapper. Presence does not prove any test run.',
'viewmap':'Fresh ArcGIS project import, all explicit folder sources and grid/colorizer/camera checks; RGB visible/numeric hidden, no Earth basemap. Delivery only.'},
'hh35':{
'advanced':'Signed19/63 bounded50m terrain and real coastal corridor, incision.dissect variant with lower/upper bounds, strict raw drainage/area and regional±100m checks.',
'armcheck':'Complete actual corrected northern arm dry footprints and fine masks, explicit nearest positive geometric gap; shared physical blocks do not imply overlap.',
'carve':'Original saddle_smoothing builder, genuine geography, strict rawD8/sea area conservation and regional relief limits. Static procedural ground, no mechanical evolution.',
'channel_fixture':'Two synthetic coastal catchments exercise area-scaled hill_streams, curving, initiation range and raw drainage conservation. Audit does not run them.',
'comparison':'Three actual common-window21x21 flat patches/relief/slope diagnostics across saved refinement trials; no general quality threshold.',
'continuous':'continuous_streams curved network terrain then raw_grade, with signed limits and actual fill counts/drainage. Distinct algorithm from saddle builder.',
'controls':'Reconstruct tributary geometry/absolute bed and hydrology attributes from actual geography and compare terrain proof; later integer job ordering corrects lexical selection.',
'edges':'Local50m adjacent step excess against surrounding trend both axes for r7-r10; artifact diagnostic, no terrain edit.',
'export':'Float64 geographic tiles and separate zero marine stage, VRT, drainage, restart/geography and optional curves; hashes/counts and mutable latest selection. Published does not mean visually accepted.',
'finish':'r7 area-scaled bank-protected Gaussian shoulder rounding/geographic noise warp and granular detail, then raw-grade fill and exact regional/drainage checks. Not sediment/erosion physics.',
'fixtures':'Synthetic domain/subset invariance, original saddle versus incision or curved network, lower bounds and raw drainage area. Versions read separately, no tests run.',
'fullcheck':'Sequential verify/sections/overlap/relief orchestrator; no additional scientific algorithm or executed evidence.',
'hill_streams':'Seeded jittered Delaunay supports, noise-resistance Dijkstra sea tree, contributing-area initiation/width/log-incision, Hermite curves and minimum distance-envelope fine ground, noise/ceiling/coast fade. Fixed procedural network, not evolving physical erosion.',
'incision':'Three passes raw_grade, receiver-guided .038m/km breach,155-1250m rounded cut widening, lower clamp and final conditioning. Records residual fill; no sediment flux.',
'network':'valley_network terrain builder and raw conditioning, same raw drainage/area/regional constraints. Source execution not inferred.',
'overlap':'Complete geographic source footprints and nested actual fjord TIFF extents, river/island/canyon/old-rift gaps. Original top-level VRT rectangle could include empty area; current descends sources.',
'polish':'r4 valley-network140m core/1020m transition protected, Gaussian warp/noise rounding then raw grade. Earlier whole-membership variant and later all-segment protection differ explicitly.',
'preview':'Actual raw packet windows, per-window palette/3x vertical lighting and bandpass gradient anisotropy; source earlier lexical latest selection. No new physical detail.',
'refine':'Actual broad-flat repair uses noise-varying minimum-slope Dijkstra lift, compressed and285m smoothed, low-gradient alluvium noise and rawgrade. Other full source family members include scaled network and protection variants; detailed progress note gives each.',
'relief':'Published GIS actual native windows/3x lighting, fixed source hashes and anisotropy metrics. Rendering only, not naturalness gate.',
'retire':'Source-only exact local regenerable height/guide packet retirement after retained selected restart/checks/copy/source evidence. Several originals have durable copies, others views or downstream use; EDGES existence alone not status proof. No deletion executed.',
'sections':'Actual GIS2.2km25m crosscuts of50m heights, shoulder detrend,>=2m/two banks for half-depthwidth; compares modeled and actual head/area groups, shared samples not independent references.',
'survey':'Exact1235cell19/63 signed patch overrides only broad screen, excludes detailed class/accepted plains/rift/protected catchments/mega-river buffer/prior footprints, derives ordinary4km coastal corridor and rule-based regional height/blend.',
'verify':'Every published height/receiver/footprint readback and raw steepestD8 terminal sea proof; exact signed cells/area, prior zero coverage and river/cargo separation, observed relief metrics. No cargo capacity or naturalness acceptance.'},
'la33':{
'carve':'Restartable inland parcels preserve exact prior/coast raw receiver routes, all new raw terminals actual sea0; ShapeLimit and river-contact holds explicit. Version fixture/logging/worker count and river exclusion changes read.',
'corridors':'Pinned realized50m main rivers/divergent grades, continuous segment/rectangle±1native cell approach screen; reserves contacts rather than inventing river terrain.',
'diagnose':'Two fixed-rim examples distinguish immediate downhill neighbor from complete path,2e-6 versus oneULP flood and height-free reachability; diagnostic no real terrain.',
'fixtures':'Synthetic coastal/inland extension sizes4/8/68, fixed rim and isolated bowl route checks; later adds NetworkFirst suite. Full versions read, no test execution.',
'install_first':'Actual two-band GIS, source/coast georeference and raw steepestD8/receiverdelta/terminalsea independent check, seam<.02m; publishes only verified outcomes with holds/planned preserved and code hashes. Not visual approval.',
'polish':'Selected actual registered parcels and adjacent join reconstruction, unchanged prior routes and all sea terminals,15x lighting. Later14panel band amplitude .65-1.48 and adjacent step<.8m gate, not generic terrain realism.',
'rehydrate':'Exact twelve reviewed input reports/source copies pinned historical registry, repeat fresh restore and exclusive control creation refusing prior owner history. Not full terrain restoration or currentness proof.',
'relief_first':'Level plain v153 network-first bounded seeded texture,0.060m/km contact+100km regional blend, fixed boundaries,6amplitude/repair attempts and registered-window ranges; bounded panels and overlapping seam windows. No physical erosion.',
'verify':'Reconciles processed/held/published catalog, exact hashes/registered metrics/bboxes, all primary faces and reports secondary joins. Incomplete processed scope distinct from fullLP.'}}

def sha(b):return hashlib.sha256(b).hexdigest()

def main(a):
 assert declared.record()['declaration']['no_world_region']
 blob=INDEX.read_bytes();assert sha(blob)==EXPECTED
 j=json.loads(blob);assert j['identity_count']==153 and len(j['packets'])==61 and not j['errors'] and j['normalized_delta_reconstruction_checked']
 progress=A/'CEAROI_PHYS_LOG_five-context-reading-progress_v1.md'
 note=progress.read_text(encoding='utf-8-sig');assert 'completingall61packets000-060andfixed153originalhashes' in note
 packets=[]
 for p in j['packets']:
  raw=Path(p['path']).read_bytes();assert sha(raw)==p['sha256'] and len(raw)==p['bytes']
  packets.append(dict(**p,semantic_review='ALL_LITERAL_PACKET_LINES_READ'))
 rows=[];read=set()
 for r in j['identities']:
  h=r['sha256'];raw=Path(r['source_capture_path']).read_bytes();assert sha(raw)==h and len(raw)==r['bytes']
  assert sha(raw.decode(r['encoding']).replace('\r\r\n','\n').replace('\r\n','\n').encode('utf-8'))==r['normalized_utf8_sha256']
  bs=r['baseline_sha256'];assert bs is None or bs in read
  aliases=[]
  for alias in r['aliases']:
   root,rel=alias.split(':',1)
   if root not in ROOTS:continue
   path=ROOTS[root]/rel.replace('\\','/')
   try:
    b=path.read_bytes();ok=sha(b)==h and len(b)==r['bytes'];aliases.append(dict(alias=alias,path=str(path),sha256=sha(b),bytes=len(b),matches=ok))
   except OSError as exc:aliases.append(dict(alias=alias,path=str(path),matches=False,error=str(exc)))
  assert any(v['matches'] for v in aliases),(h,aliases)
  family=r['family'];p=Path(family);context=p.parent.name;stem=p.stem.removesuffix('_source')
  semantic=NOTES[context][stem]
  rows.append(dict(sha256=h,path=r['path'],bytes=r['bytes'],aliases=r['aliases'],family=family,mode=r['mode'],baseline_sha256=bs,
      source_capture_path=r['source_capture_path'],packet_spans=[p['number'] for p in j['packets'] if h in p['sources']],
      semantic_review='COMPLETE_LITERAL_BODY_READ' if bs is None else 'COMPLETE_LITERAL_BASELINE_AND_ALL_DELTAS_READ',
      semantic_note=semantic,detailed_variant_semantics=str(progress),fresh_alias_checks=aliases))
  read.add(h)
 assert len(rows)==153 and len({r['family'] for r in rows})==100
 result=dict(scope='FROZEN_FIVE_CONTEXTS_153_COMPLETE_SOURCE_REVIEW',source_scope=j['source_scope'],source_scope_sha256=j['source_scope_sha256'],
   index=str(INDEX),index_sha256=EXPECTED,identities=153,source_bytes=sum(r['bytes'] for r in rows),families=100,packet_count=61,
   packet_characters=j['characters'],presentation_modes=dict(collections.Counter(r['mode'] for r in rows)),
   semantic_states=dict(collections.Counter(r['semantic_review'] for r in rows)),records=rows,packets=packets,
   excluded_predecessor_context=j['excluded_predecessor_context'],frozen_capture_shared_rows=j['shared_rows'],frozen_capture_shared_sha256=j['shared_sha256'],
   detailed_semantic_note=str(progress),detailed_semantic_note_sha256=sha(progress.read_bytes()),
   target_imports=0,target_executions=0,world_cells_read=0,images_decoded=0,shared_csv_writes=0,errors=[])
 dest=a.out/'CEAROI_PHYS_LOG_five-context-source-coverage_v1.json';dest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({k:v for k,v in result.items() if k not in ('records','packets','excluded_predecessor_context')}),flush=True)

if __name__=='__main__':dispatch(main)
