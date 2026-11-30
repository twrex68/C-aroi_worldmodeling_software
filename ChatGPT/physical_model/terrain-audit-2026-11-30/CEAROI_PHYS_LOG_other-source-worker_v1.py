"""Capture exact remaining other-hint source text and static role evidence only."""
import ast
import csv
import hashlib
import json
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

REVIEWED={
0:'Ruling Markdown section/fence index and fresh coverage skeleton; no clause inference',
3:'Raster hillshade montage; fixed kilometre pixel spacing and vertical exaggeration',
6:'Historical audit file hashes, array shape/dtype access and compact report/ledger inventory',
7:'Proposed polish documentation/contract validation, immutable source snapshot and provenance packaging; no model run',
8:'Registry selected-row and audit-note display',9:'Tracked polar L8 runner retry/rename and plate dispatch',
10:'Per-array exact wind predecessor null comparison; B-only keys permitted',
12:'Git working-file prose/link checks',15:'Historical source snapshot copying and late status hash comparison',
16:'Sixteen obligations-gate malformed declaration probes over fixture registry; no target terrain',
17:'Tracked LP L8 v12 retry/rename and plate dispatch',
18:'Owner receipt window accounting using filesystem mtime and explicit derived chronology',
24:'Precipitation and aridity display classes plus seasonal figure; not the precipitation producer',
26:'L6 v10 lever-B tracked retry with lake/ET inputs; success test is output existence',
27:'Registry row regex display',35:'Registered plain strip raster raking-light view with 15x slope amplification',
37:'Historical owner-result and checkpoint allowance reconciliation',
39:'Deterministic seed-stratified registry sample and superseded-row export',
40:'Historical receipt timestamp accounting and resource reconciliation over specified directories',
42:'Owner receipt window accounting using filesystem mtime, heuristic scope categories',
47:'Tracked LP L8 v11 retry/rename and plate dispatch',
51:'ACC transport estimate from wind stress, empirical form drag and explicit Earth scaling; summary mutation',
52:'D8 steepest-descent direction histogram, isotropic cell/diagonal diagnostic ignoring actual anisotropy',
55:'Tracked LP L8 v15 retry/rename and plate dispatch',
58:'Historical relief ceiling clamp, imported subsea pit fill, sea zeroing and checked elevation save',
62:'Tracked LP L8 v13 retry/rename and plate dispatch',63:'Registry key/source-file counts and sample display',
64:'Exact-count text replacement of audit counts and registry description',
67:'Hash-pinned historical registry sample replay plus literal quote validation and optional fresh snapshot write',
72:'Kav Lasi author text recorder and JSON/CSV registry regeneration',75:'Registry status/carrier counts',
78:'Author spelling recorder and JSON/CSV registry regeneration',83:'Koppen raster palette display and summary legend',
89:'Exact-count 60/40 ruling text/JSON/CSV replacements',
91:'Tracked LP L8 v10 retry/rename and plate dispatch',
92:'Witness-forest versus D8 diagnostic across saved height stages; isotropic, not metric referee',
93:'Core-dominance author recorder and JSON/CSV registry regeneration',
97:'Historical L2 stage C/D/E/F/plate shell chain; directory-existence skip, retry loops and captured pipe exit display',
113:'Tracked LP L8 v14 retry/rename and plate dispatch',
114:'General per-array wind null comparison, B-only keys permitted',
136:'Historical Ela Tarem L3 reuse/reassembly stage chain and scoring dispatch; directory-existence skip',
144:'Tracked eight-sheet L8 v8 retry/rename and plate dispatch',146:'BOM-only empty historical PowerShell file',
147:'First-harmonic air2d circulation/land lag diagnostic using wind-v7 phase routine'}
REVIEWED.update({
36:'L8 rollout terminal-basin watch and mass-report summary; mean-step cell areas and residual report copied, no new closure',
86:'LINZ parent-tile contributor metadata fetch/hash retention, explicitly no pixel attribution or scalar uncertainty weight',
88:'Partial precipitation phase-lag screen by G-new/G-old ratio; winds/moisture unchanged and consistency explicitly partial',
90:'Carrand falls graph edge/port from priority-flood first-lake entry and parent path over historical heights',
118:'Array save/load sidecar hashes and statistics; strict false omits hash, not a scientific validator or crash diagnosis',
123:'Historical erosion sweep hillshade montage with fixed kilometre pixel spacing'})
REVIEWED.update({2:'Early coarse Koppen classification using continentality-scaled seasonal temperatures and two-half rain proxies',
70:'Direct sparse LU ocean solve and true raw residual; OOM re-raised despite docstring fallback claim',
71:'Historical polar bathymetry ring-ridge v15 over v14, author-rule source claim, geometry mutation',
76:'Historical polar bathymetry annular ring/three sea wall v14 over v13, geometry mutation',
105:'Early Sverdrup row integration reset at land plus heuristic ACC, saves fields/summary/figure',
149:'Early prescribed zonal wind belts, stress/curl and display; no interactive 2D atmosphere solve'})
for i in (32,134,130,138,95,145,73):REVIEWED[i]='Historical 1.5-layer thermocline, outcrop column branch, distinct skin and layer Ekman velocities; full v20 baseline and every exact version delta'
for i in (31,46,98,109,33):REVIEWED[i]='Historical EBM/continentality/pressure geostrophic-friction wind, prescribed zonal belt, capped speed and gust stress; full v20 baseline and every exact version delta'
for i in (141,133,49):REVIEWED[i]='Historical upwind advect-relax sparse SST solve, mean correction and interpolated delivery; full v20 baseline and every exact version delta'
for i in (61,30,131):REVIEWED[i]='Portable rederived thermocline and upwind thermal core with zonal anomaly/freezing clamp; full v3 baseline and every exact version delta'
for i in (56,87,111):REVIEWED[i]='Overflow/ice-albedo EBM outer coupling, held core velocities, optional coastal Ekman uplift; full v3 baseline and every exact version delta'
DELTA={32,134,130,138,95,145,31,46,98,109,141,133,61,30,56,87}
REVIEWED.update({
43:'Later monsoon L6 hybrid: directional moisture proxy plus calibrated empirical factors, annual winds, local-equilibrium signed monsoon multiplier,21calendar bins',
68:'Early two-solstice L6 parameterization: upwind fetch, shadow/monsoon/current multipliers, smoothing and unweighted climate summaries',
85:'Historical v23 L6: moisture proxy upwind solve, orographic sink and independent calibrated parametric rainfall,21calendar bins',
116:'Historical v13 L6: symmetric EDT oceanicity, terrain-wind uplift, zonal/ITCZ/subsidence/lake factors,12months and global land calibration',
119:'Exact-count historical report/session-note corrections',
122:'Registry locator masks/cell geography and staged filename existence checks; no consumer execution proof',
126:'Same16 gate declaration fixtures as before-script, different output filename; complete source read',
128:'Registry source-filtered row display',135:'Derived mtime owner-receipt window/group accounting',
152:'Eight synthetic lifecycle/reference-gate adversarial probes; fixture mutation/hash rebinding, no real-bank admission',
156:'Derived mtime owner-receipt window/group accounting',158:'Stored test-suite summary/failure text display'})
REVIEWED.update({
1:'Historical procedural detail producer: multifractal ridge seed, cone apron, one accumulation carve, masked floors/coasts and analytic bathymetry; declared DEM-grade not qualification',
4:'Historical narrative/current postprocessor: fixed500m active depth plus Ekman skin drift, gyre diagnostics, hardcoded narrative recommendations and mutation of L4 output',
19:'Historical receipt/source/retention audit with exact file hashes and NPZ header-only stream, reused numerical verifier',
21:'Historical coarse Stommel matrix assembly with depth drag, pole exclusion and diagonal equilibration',
53:'Rain-shadow/inland-gradient diagnostic using nearest range/coast spherical queries, glyph-key heuristic and elevation-decile fallback',
60:'Early annual pressure-balance wind with latest-available EBM feedback, caps and overwritten version0 output',
66:'Historical12monthly Koppen approximation with continuous summer aridity threshold and incorrectly named Am/Aw predicates',
80:'Early corrected stationary wind belt recipe, Earth-to-project air density change; full baseline plus exact complete delta',
82:'Registry carryover documentation generator with proposed regex-to-stage assignments, not implementation proof',
84:'Early prescribed monthly migrating zonal wind, zero meridional wind and stress/curl output',
96:'Range-name author-picture binding recorder, exact targeted decision replacement and JSON/CSV regeneration',
99:'Historical ten-sheet and before-after hillshade/ramp montage plus pit-fill difference visualization',
100:'Later Koppen with separate Earth-year rainfall basis, solved air phases and21calendar bins;10-versus11season split',
101:'Historical audit-report A2 text injection and corrections; no new terrain computation',
104:'Early monthly linear pressure-balance wind, feedback temperatures, capped stress curl and interpolated annual fields',
106:'Historical analytic Sverdrup row/periodic integration without western boundary closure; transport mislabeled as speed',
121:'L6 land-source recycling diagnostic: exact phase operator/subprocess string, land-only solve and precipitation-weighted ratio; retained dead original producer code',
142:'Historical exponential western-boundary correction to saved Sverdrup interior, transport fields explicit',
150:'Historical depth-drag Stommel sparse solve with AMG/GMRES or direct fallback, saved transport and depth-normalized velocity',
154:'Interior summer convection multiplier, fitted to Earth benchmark seasonal fraction with unchanged moisture proxy',
155:'Historical full-resolution Stommel GMRES/ILU solve, pole exclusion and equilibration; derivative transport saved under speed labels'})
DELTA.add(80)


def main(a):
    assert declared.record()['declaration']['no_world_region']
    roster=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/othersource_r1/out/CEAROI_PHYS_LOG_other-source-index_v1.json')
    selected=json.loads(roster.read_text(encoding='utf-8'))['records']
    rows=[]
    for i,row in enumerate(selected):
        path=Path(row['path']);raw=path.read_bytes();sha=hashlib.sha256(raw).hexdigest()
        assert sha==row['sha256'],str(path)
        source=raw.decode('utf-8-sig');dest=a.out/('%03d_%s.txt'%(i,path.name))
        dest.write_text(source,encoding='utf-8')
        record=dict(index=i,path=str(path),sha256=sha,bytes=len(raw),text_path=str(dest),state='CAPTURED_PENDING_SOURCE_BODY_REVIEW')
        if i in REVIEWED:
            record.update(state='OPERATION_BASELINE_AND_TRANSITIONS_READ' if i in DELTA else 'COMPLETE_SOURCE_BODY_READ',role=REVIEWED[i],
                basis='Complete source text or complete baseline plus every exact executable delta read; dependencies, historical execution and author adoption remain separate')
        if path.suffix=='.py':
            try:
                tree=ast.parse(source)
                record.update(imports=[ast.unparse(n) for n in ast.walk(tree) if isinstance(n,(ast.Import,ast.ImportFrom))],
                    functions=[dict(name=n.name,start=n.lineno,end=n.end_lineno) for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))],
                    calls=sorted({ast.unparse(n.func) for n in ast.walk(tree) if isinstance(n,ast.Call)}))
            except SyntaxError as e:record['syntax_error']=str(e)
        rows.append(record)
    dest=a.out/'CEAROI_PHYS_LOG_other-source-index_v1.json'
    dest.write_text(json.dumps(dict(roster=str(roster),roster_sha256=hashlib.sha256(roster.read_bytes()).hexdigest(),records=rows),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(files=len(rows),source_bytes=sum(r['bytes'] for r in rows),world_cells_read=0,target_executions=0)),flush=True)


if __name__=='__main__':dispatch(main)
