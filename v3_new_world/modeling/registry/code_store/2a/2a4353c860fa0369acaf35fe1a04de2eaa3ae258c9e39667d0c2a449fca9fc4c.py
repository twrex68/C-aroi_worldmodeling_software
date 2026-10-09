"""Preserve the reference index and source snapshot for a proposed instruction set."""
from pathlib import Path
import json, sys, shutil
from datetime import datetime
ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'ChatGPT/terrain_fidelity_review_20260925'
sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
import cearoi_provenance_v1 as PV
OUT=BASE/'package_provenance_v1'
OUT.mkdir(exist_ok=False)
report=json.loads((BASE/'reference_review_v1/report.json').read_text(encoding='utf-8'))
notes={
'T01':'Africa overview: coherent plateaus, rift/lake relationships and continental margins; use broad structure, not tiny illustration texture as a metric.',
'T02':'Central/eastern Africa: branching drainage within lowland/upland gradients; useful terrain-network integration.',
'T03':'Reno raised-relief sheet: alternating ranges and basins, oblique presentation and strong shadows; no numeric height inference.',
'T04':'Alps relief: connected ridge/valley hierarchy, major transverse valleys, adjoining lowlands and lakes; strong mountain-form reference.',
'T05':'Monterey bathymetry: branching submarine canyon network within shelf and slope; preserve trunk/tributary hierarchy.',
'T06':'Southern-ocean bathymetry: coherent ridges, plateau provinces, islands and quieter basin fields.',
'T07':'Arctic bathymetry: broad basins, ridge systems and shelf transitions; regional marine organization.',
'T08':'Global relief: continent-to-ocean continuity and tectonic-scale structure; global resolution is not a local detail target.',
'T09':'Norwegian Sea diagram: shelf, plateau and basin depth relationships; arrows are circulation annotation, not terrain.',
'T10':'Gulf/Caribbean relief: variable shelves, slope transitions, broad basins and detailed margins.',
'T11':'Alabama-named sculpted illustration: nested valley incision, scarps and upland remnants; geographic/data provenance unverified, use qualitative form only.',
'T12':'Oblique stylized Europe: broad terrain masses and presentation; depth of field and heavy texture are not physical evidence.',
'T13':'Asia globe: Himalayan front, Tibetan interior and adjacent lowlands; globe projection changes apparent scales.',
'T14':'Europe elevation atlas: ranges and drainage within broad altitude regions; useful overview legibility.',
'T15':'Stylized island/contour sculpture: ridge, scarp and valley readability; exaggerated relief and schematic forms need independent validation.',
'T16':'Europe physical atlas: continental contrasts, multiple range families and restrained river overlay.',
'T17':'Georgia: low-relief branching drainage and transition from dissected upland to coastal plain; colours encode height rather than relief amplitude.',
'T18':'Greenland bed below ice: basin interior, mountainous margins and marine continuation; not the visible ice surface.',
'T19':'Greenland ice-sheet map: broad smooth ice surface with detailed exposed margins; do not copy bedrock texture onto the ice.',
'T20':'Greenland paired bed/thickness fields: distinct physical quantities; colours cannot be compared as one elevation product.',
'T21':'Himalayas oblique illustration: front/hinterland contrast and dramatic high relief; tilt-shift and exaggerated peaks are style evidence.',
'T22':'India neutral relief: Himalayan escarpment, dissected highlands and broad lowland drainage; useful subdued-shading comparison.',
'T23':'Hawaiian topo/bathy: visible islands are tops of large submarine edifices; structural continuity and inter-island relief.',
'T24':'Kansas: organized tributaries, broad low-relief slopes and local scarps; abundant detail without universal mountains.',
'T25':'Global bathymetry: coherent ocean ridges and fracture-zone pattern; not uniform noise across the abyss.',
'T26':'North Atlantic globe: ridge segmentation, cross-basin structure and continental shelves; separate geology from data/render artifacts.',
'T27':'Minnesota: contrasting lake-rich terrain, river corridors and smoother country; water bodies are part of the regional structure.',
'T28':'Coastal peninsula: relief spine, asymmetric coast transitions and adjacent marine form; small illustration is not a quantitative shelf model.',
'T29':'Madagascar elevation map: elongated interior high ground with asymmetric margins and coastal lowlands.',
'T30':'Wisconsin: fine dissection, broad drainage corridors and lake-rich/plain contrasts.',
'T31':'Africa physical overview: drainage, lakes and plateau/rift geography; supports basin-scale organization.',
'T32':'Oregon: mixed volcanic, mountain, basin and plateau forms; density and relief vary across provinces.',
'T33':'Pennsylvania: curving parallel structural ridges, longitudinal valleys and transverse drainage; trellis is geology-specific.',
'T34':'Scandinavia 1: deeply branching fjords, substantial intervening uplands and widespread roughness; direct R94 visual target.',
'T35':'Scandinavia 2: continuous dissected western upland transitioning to gentler eastern terrain; direct R94 visual target.',
'T36':'Scandinavia 3: intricate fjord margin and densely sculpted high interior; snow/white colouring is not a height measurement.',
'T37':'Europe shaded relief: strong range systems over relatively quiet plains; subtle fine structure remains legible.',
'T38':'Labelled seabed perspective: seamounts, ridge, channel and low-relief bedforms; do not reproduce survey/presentation striping.',
'T39':'South America: cordilleran spine and enormous tributary-fed lowland basin; useful super-river context.',
'T40':'Africa physical wall map: broad uplands, basins, rift lakes and connected rivers with restrained shading.',
'T41':'Texas: plateau/escarpment transitions and drainage dissecting broad plains; lowlands retain regional character.',
'T42':'NE Atlantic and North Sea bathymetry: shelves, ridges, troughs and deep-basin contrast; supports varied marine provinces.',
'T43':'Stylized valley/contour close-up: sharp ridges and legible valley floors; unverified map geometry/labels, use appearance only.',
'T44':'Greenland surface and surrounding bathymetry: separate ice-covered land, rugged margins and seabed; sectional fields must retain their identity.',
'T45':'US shaded relief with rivers/lakes: mountains, plateaus, plains and main rivers readable together at continental scale.',
'T46':'US physical atlas: major drainage and range/lowland hierarchy; useful final overview reference.',
'T47':'Washington: interlocking mountain valleys, volcanic centres, large trunk drainage and strong lowland contrast.',
'H01':'South America waterways: dense nested tributaries feeding dominant continental trunks; line map does not establish perennial discharge.',
'H02':'California hydrology: connected regional valleys and trunk systems organized by mountain/lowland geography.',
'H03':'Europe simplified hydrology: legible major-river hierarchy; different selection/generalization from the dense network maps.',
'H04':'Oregon Strahler-order map: branching tributary hierarchy, trunk emphasis and strongly contrasting drainage density; major reference for network structure.',
'H05':'Canada drainage/water-lines map: rivers and lake-rich regions form one water network; distinguish mapped water bodies from terrain texture.',
'H06':'US major hydrography: broad tributary-to-trunk hierarchy over relief; selection and line widths are cartographic.',
'H07':'Europe hydrology over relief: rivers occupy coherent basins and valleys; useful final terrain/network overlay target.',
'H08':'US dense hydrography: nested basin structure, many small tributaries and varied regional density; do not turn every displayed line into a perennial river.',
'H09':'Washington Strahler-order map: fine branches merge into larger trunks with visible watershed structure; complements T47.'}
assert len(report['inputs'])==56 and set(notes)=={x['id'] for x in report['inputs']}
def link(label,path):
    return f'[{label}](<{path.as_posix()}>)'
index=['# Complete reference-image index','',
       'All 56 images were visually reviewed on the contact sheets below. T01–T47 are topography/bathymetry; H01–H09 are hydrology. IDs belong to this review and do not reuse the older style study’s R IDs. Observations are qualitative; original cartographic/data provenance has not been verified for every downloaded image.','',
       'Source dimensions and SHA-256 hashes are preserved in '+link('report.json',BASE/'reference_review_v1/report.json')+'.','',
       '**Contact sheets**','']
for name in sorted({x['contact'] for x in report['inputs']}):
    ids=[x['id'] for x in report['inputs'] if x['contact']==name]
    index.append('- '+link(f'{ids[0]}–{ids[-1]}',BASE/'reference_review_v1'/name))
index+=['','**Per-image observations**','','| ID | Source image | Native size | Observed contribution and limits |','|---|---|---|---|']
for r in report['inputs']:
    index.append(f"| {r['id']} | {link(Path(r['path']).name,ROOT/r['path'])} | {r['width']} × {r['height']} | {notes[r['id']]} |")
idx=BASE/'REFERENCE_INDEX.md'
if idx.exists(): raise RuntimeError('Refuse index overwrite')
idx.write_text('\n'.join(index)+'\n',encoding='utf-8')
sources=[
'AGENTS.md','ChatGPT/AGENTS.md','prompts/CEAROI_MASTER_PROMPT_physical.md',
'AUTHOR_RULINGS_2026-09-24_R88.md','AUTHOR_RULINGS_2026-09-24_R89.md',
'AUTHOR_RULINGS_2026-09-25_R90.md','AUTHOR_RULINGS_2026-09-25_R91.md','AUTHOR_RULINGS_2026-09-25_R92.md',
'AUTHOR_RULINGS_2026-09-25_R93.md','AUTHOR_RULINGS_2026-09-25_R94.md','AUTHOR_RULINGS_2026-09-25_R95_R97.md',
'CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_S12_STAGES_G_A_B_DOSSIER_2026-09-24.md',
'CEAROI_S11_TERRAIN_DETAIL_ARCHITECTURE_2026-09-24.md','CEAROI_SOURCE_LIST.md',
'ChatGPT/CEAROI_TERRAIN_DETAIL_COMPARISON_2026-09-20.md','ChatGPT/CEAROI_BATHYMETRIC_DETAIL_PROPOSAL_2026-09-20.md',
'ChatGPT/map_style_synthesis_20260923/STYLE_GUIDE.md',
'v3_new_world/modeling/scripts/l3_uplift_field_v9.py','v3_new_world/modeling/scripts/l3_mountain_lem_v10.py',
'v3_new_world/modeling/scripts/l3_glacial_v2.py','v3_new_world/modeling/scripts/l3_plains_stage_v2.py',
'v3_new_world/modeling/scripts/cearoi_f5_metrics_v1.py','v3_new_world/modeling/scripts/plates_sheet_build_v1.py']
inputs=[]
for rel in sources:
    p=ROOT/rel
    dest=OUT/'source_snapshot'/rel
    dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(p,dest)
    inputs.append(dict(path=rel,sha256=PV.sha256(p),snapshot=dest.relative_to(OUT).as_posix()))
for p in sorted((ROOT/'Review/overlays and ai output/S12_sheet_build').glob('*.png')):
    inputs.append(dict(path=p.relative_to(ROOT).as_posix(),sha256=PV.sha256(p),role='completed candidate plate inspected; hash only'))
for name in ['SUGGESTED_INSTRUCTIONS.md','REVIEW.md','REFERENCE_INDEX.md']:
    p=BASE/name
    inputs.append(dict(path=p.relative_to(ROOT).as_posix(),sha256=PV.sha256(p),role='review deliverable'))
manifest=dict(created=datetime.now().astimezone().isoformat(),scope='Reference review and proposed instructions; no physical model producer run',reference_count=56,topography_count=47,hydrology_count=9,reference_manifest='reference_review_v1/report.json',inputs=inputs,note='Source snapshot taken at packaging time; active development may continue. Review findings apply to specified completed candidates, not unseen future builds.')
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf-8')
PV.write_provenance(OUT,dict(why=dict(authority='Author reference review request 2026-09-25; R73-1',reason='Preserve reference index, review deliverables and consulted code/document snapshot',requested_by='author via Codex'),run=dict(command=sys.argv,cwd=str(Path.cwd()),return_code=0),code=PV.code_record(Path(__file__)),inputs=inputs,freeze=None,seeds={},parameters=dict(reference_count=56),environment=PV.environment(),outputs=PV.files_of(OUT),producer_report=manifest,note='No production terrain inputs changed; explicit ChatGPT provenance sidecar.'))
print(json.dumps(dict(reference_count=56,source_snapshots=len(sources),index=str(idx)),ensure_ascii=False))
