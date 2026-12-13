"""Consolidate existing terrain evidence and the complete scan into ODS/DOCX.

ODS is written as standard ODF because the bundled spreadsheet API exposes
XLSX, not the author's requested ODS. No model, terrain or formula is run.
The DOCX is a formatting intermediate for native Word conversion to ODT.
"""
import csv
import hashlib
import json
import re
import sqlite3
import xml.sax
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

AUDIT='ChatGPT/physical_model/terrain-audit-2026-11-30'
FINDINGS=[
('K01','Specific author rulings and geography','KEEP REQUIRED','Current registry, source maps, named feature controls, registration and datum contracts','They define the actual world; a generic scientific or statistical rule cannot replace a specific ruling.','Preserve original quote and carrier. Incidental map relief is not an approved height source.','Authored-geography evidence; current gates; REGISTRY'),
('K02','Complete approved F3 construction','KEEP AND REUSE','fv31/fv32 complete recipe, 15 catalogued sources, controls, inputs, accepted sample and replay','Exact approved visual result and a recorded bit-exact reconstruction already exist.','One accepted sample and hybrid procedural construction; no automatic family or physical-history validation.','approved_constructions/lp_f3_v5.json; rp118 REPLAY; fresh F3 reuse audit'),
('K03','F3-derived ordinary fjord integration','KEEP INTEGRATION','rr46/fjord source route, ownership masks, seams, revised-bank exclusions and signed products','The complete carve/recut integration exists; copying a noise helper and rebuilding a new pipeline loses solved work.','Saved fq48 coverage is historical; publication/readback does not accept every tile or complete LP.','F3 reuse audit; fq48 CHECK; rr46/fjord/build.py'),
('K04','Current district bindings and plains dependencies','KEEP AND INCORPORATE','district_carver, lp_district_window, ruled patches, overlap/plain masks, registered measurements, actual v130/v153 dependency chains','They preserve controls and explicit refusal boundaries and support existing constrained plains work.','Generic ruled-map height dispatch remains held. Older version numbers are not proof of dead code.','District/control continuation; district_carver.execute; lp_district_window.execute_binding'),
('K05','Named lake depths and stages','KEEP REQUIRED','Accepted relative-depth payloads, D-109 current-stage bindings, masks and source identities','These are separately accepted controls and should not be regenerated to repair another terrain generator.','A correct lake bed/control binding is not finished banks, flow or navigation.','Terrain-data evidence; lp_named_lake_controls; D-109 profiles'),
('K06','Cargo and northern/Saral waterways','KEEP GEOMETRY AND CONTROLS','Signed courses, lake attachments, cross-section builders, shared confluence/turn surface and clearance tests','They carry existing route, width, depth and lake-ownership work.','Current, swept-bend passage and powered round trip remain unproved; 5 m is an illustrative trial.','lp_waterway; lp_north_waterway; D-111 navigation profile'),
('K07','Reference datasets and registered ranges','KEEP WITH ROLE LIMITS','Boulder terrain, fjord/coast surveys, class examples, eligibility/exclusion masks, licences and measured ranges','They supply empirical shape/measurement evidence. Reacquisition is unnecessary where retained source support is adequate.','DTM/DSM, water/works/canopy, datum and scale limits remain. GPX is a trail, not a DEM; finer resampling creates no detail.','Reference-use evidence; terrain-data evidence; annotated bibliography'),
('K08','Native history, finite basins and bank state','KEEP EXPERIMENTAL','terrain_history, terrain_basins, terrain_lateral and focused tests; original precision-failure fixture','Persistent material and finite water/solid custody, control and restart corrections are useful independent assets.','Custom reduced solver, not F3-approved terrain. Stored spill routes are not yet the river-discharge graph.','938d560cd; 23 native tests; code review of _advance_water and route'),
('K09','Analytical and defect regression tests','KEEP AND TARGET','Independent operator cases, simultaneous-deepening, cap/cover, sink, metric, control, seam and restart cases','They protect specific previously observed defects and numerical/interface properties.','A test for an older solver cannot validate a different law; copied expected values can repeat implementation defects.','ph115/regression; test_native_terrain_growth; test_landscape_incision; focused logs'),
('K10','Project gates and owned jobs','KEEP SIMPLE','README.txt, current gates, source identity, bounded resource ownership, explicit acceptance distinctions','They limit costly unapproved work and unsupported readiness claims.','Do not turn gates into another universal bank quota or registry bookkeeping campaign.','Accepted audit section 4; current gates; NIST AI 600-1; final SSDF 1.1'),
('H01','Early global and late-October terrain fields','HISTORICAL ONLY','Keep original rulings/registration, useful code deltas, compact receipts and representative failure evidence','Coarse/native initializers and rejected LP heights do not supply the required final terrain.','Some controls and code remain consumers; do not delete whole trees or re-admit obsolete heights by relabelling.','Approaches A01-A07 A34; rejection chronology'),
('H02','Failed tf111 whole-generator approaches','SUPERSEDED GENERATORS','Retain source history and unique r4/r5 failure witnesses; keep helper imports and tests','The reported repeated layouts and large dry fills fail the articulated comparison. Their outputs must not seed production.','terrain.py forest and growth.py erosion_step/topology still have explicit consumers. Whole-file removal is premature.','tf111 REPORT; va112 twig audit; source import review'),
('H03','Other rejected targets and experiments','HISTORICAL OR RETIREMENT REVIEW','Negative asset identities, source/diagnosis and representative fixtures from lv87 qr91 cd106 ad107 and related experiments','They preserve why a path failed, not a usable terrain starting surface.','A rejection establishes no-production use, not absence of diagnostic or regression value for every payload.','rejected_terrain_v1.json; approach registry; retained visual inspection'),
('H04','Legacy uplift erosion glacial and rendering models','SELECTIVE COMPONENT REUSE','Retain named numerical/registration/control fixes and exact executed recipes; retire whole-model readiness claims','Real physical kernels coexist with geometric troughs, clamps, fits, post-texture and display-only construction.','A shaped glacial valley is not ice-dynamics validation; a display shader is not physical height or navigation proof.','Approaches A04-A13 A29 A30; terrain-code evidence'),
('H05','Repeated microscopic contact/calibration runs','ARCHIVE COMPACTLY','Latest exact controls, meaningful boundary/failure witnesses, measurements and source recipe','They can prove local corrections while adding little evidence of complete landform realism.','Do not generalize one successful crop or keep repeating a solved scalar adjustment without a decision it changes.','Attempts 1-26; D02 and coast/shelf evidence; NASA decision analysis'),
('H06','Historical source snapshots and alternate worktrees','PRESERVE THEN COMPACT','One immutable source per identity plus history, manifests, dirty changes and required executable paths','Many identical copies can be stored once, but path-based run replay and branch state are real dependencies.','No whole-worktree removal without branch/dirty-state and consumer review. Duplicate bytes alone do not make every copy expendable.','Fresh code-duplicate inventory; prior source-groups; current dirty status'),
('R01','Compiled and tool caches','REMOVAL CANDIDATE','Retain environment locks and source; listed cache bytes are normally regenerable','No unique terrain state is established by compiled bytecode or a compiler cache.','Approval plus fresh identity/live-process checks required; installed package RECORD or pinned fixtures may constrain individual files.','Fresh scan CACHE category; no cache deletion authorized'),
('R02','Exact duplicate diagnostic exports','D04 EXECUTED','Keep complete export_r2 package and both rounds receipts, images and sources','Six older TIFFs added no unique content: full hashes and byte comparisons matched retained counterparts.','Historical export audit needs its existing folder override or restored identical old paths.','D04 approved proposal and removal receipt'),
('R03','Redundant audit/render intermediates','LOW PRIORITY COMPACTION','Keep final ODT/ODS, evidence provenance, source builders and lossless compact catalogs','Repeated render/work/catalog formats are not terrain assets; do not spend expensive model time chasing tiny savings.','Only D01/D02 were approved/executed here. Newly generated SQLite/work files remain until approved for removal.','D01/D02 receipts; final scan outputs'),
('R04','Exact large staging duplicate','D05 REMOVAL PROPOSED','Keep the identical content-addressed orphan blob, source/owner/failure records and restoration map','A 1,186,423,906-byte staging NPZ has no unique content: fresh streamed hash and byte comparison matched the retained blob.','No journal commit is claimed. Author approval, fresh identities and live-use checks required before removal.','ar01c/duplicate_r1/out/D05-PROPOSAL.json'),
('R05','Large historical uplift scratch fields','RETIREMENT REVIEW','Three field.bin working files total 26,185,039,872 bytes; keep needed authored controls and unique failure evidence separately','Old numerical uplift scratch is not an approved current LP terrain source. These are high-volume review targets, not proven duplicates.','Do not delete by _work name or legacy rejection alone; exact remaining consumer/control dependence was not closed here.','Fresh scan of three rf1 _work_uplift_field directories; historical terrain/source evidence'),
('P01','Published terrain releases and restart ownership','PROTECT PENDING RESOLUTION','Active GIS/source paths, immutable release manifests, stages, fixed control footprints, restart state','Deleting an old-looking tile can break a VRT, a neighbour seam or a replay.','Not every retained published tile is active or visually accepted. Resolve ownership before selecting a physical-retirement set.','Terrain-data evidence; full scan PUBLISHED_RESTART category'),
('P02','Unresolved datasets and historical bulk arrays','HOLD DATA REVIEW','Retain payloads whose producer, role or current consumer cannot be established from this audit evidence','Unknown is not unnecessary; filenames and file size are insufficient deletion evidence.','The review is complete with this protective disposition; it is not an invitation to resume exhaustive source bookkeeping.','Fresh file assessment; prior dataset currentness/lineage catalogs'),
('P03','Environments and package distributions','KEEP DEPENDENCIES','Current locked toolchains and historical replay version records','Removing environments arbitrarily can make retained code or exact F3 replay unusable.','Environment consolidation requires an explicit supported replacement; caches are considered separately.','Fresh ENVIRONMENT category; F3 runtime catalog'),
('P04','Other worldbuilding and canon content','OUTSIDE TERRAIN CLEANUP','Preserve authored canon, biology, wiki, artwork and unrelated project files','Project-wide enumeration includes material that terrain cleanup does not govern.','No negative usefulness inference or removal authority from being outside the terrain path.','Fresh PROJECT_CONTEXT classification; locked canon'),
]


def plain(value):
    return re.sub(r'\[([^\]]+)\]\([^)]*\)',r'\1',value).replace('`','').replace('**','')


def source_approaches(root):
    rows=[]
    for line in (root/AUDIT/'CEAROI_PHYS_LOG_terrain-failure-registry_v1.md').read_text(encoding='utf-8').splitlines():
        if line.startswith('| A'):
            fields=[plain(x.strip()) for x in line.strip('|').split('|')]
            rows.append(fields[:4])
    assert len(rows)==48
    return rows


def cell(value,header=False):
    style=' table:style-name="Header"' if header else ''
    if isinstance(value,(int,float)):
        return '<table:table-cell'+style+' office:value-type="float" office:value='+quoteattr(str(value))+'><text:p>'+str(value)+'</text:p></table:table-cell>'
    return '<table:table-cell'+style+' office:value-type="string"><text:p>'+escape(str(value or ''))+'</text:p></table:table-cell>'


def ods(path,tables):
    ns='xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0"'
    counts={}
    widths={'Assessment':[1.5,7,5,14,14,14,12],'Scan totals':[6,6,3,4,22],
            'Groups':[3,20,6,3,4,6,22],'Approaches':[11,20,20,22],
            'Code duplicates':[15,3,4,4,25,9],'Gaps':[3,27,30]}
    with ZipFile(path,'w',compression=ZIP_DEFLATED,compresslevel=1) as z:
        z.writestr('mimetype','application/vnd.oasis.opendocument.spreadsheet',compress_type=ZIP_STORED)
        with z.open('content.xml','w') as raw:
            def write(text):raw.write(text.encode('utf-8'))
            styles=''.join('<style:style style:name="Col'+str(w)+'" style:family="table-column"><style:table-column-properties style:column-width="'+str(w)+'cm"/></style:style>' for w in {1.5,3,4,5,6,7,9,11,12,14,15,20,22,25,27,30})
            write('<?xml version="1.0" encoding="UTF-8"?><office:document-content '+ns+' office:version="1.2"><office:automatic-styles>'+styles+'<style:style style:name="Header" style:family="table-cell"><style:table-cell-properties fo:background-color="#163D53" fo:wrap-option="wrap"/><style:text-properties fo:color="#FFFFFF" fo:font-weight="bold"/></style:style><style:style style:name="Body" style:family="table-cell"><style:table-cell-properties fo:wrap-option="wrap"/><style:text-properties fo:font-size="10pt"/></style:style></office:automatic-styles><office:body><office:spreadsheet>')
            for name,headers,rows in tables:
                columns=''.join('<table:table-column table:style-name="Col'+str(w)+'" table:default-cell-style-name="Body"/>' for w in widths.get(name,[3,25,4,3,6,6,15,6]))
                write('<table:table table:name='+quoteattr(name)+'>'+columns+'<table:table-header-rows><table:table-row>'+''.join(cell(v,True) for v in headers)+'</table:table-row></table:table-header-rows>')
                n=0
                for row in rows:
                    write('<table:table-row>'+''.join(cell(v) for v in row)+'</table:table-row>');n+=1
                counts[name]=n;write('</table:table>')
            write('<table:database-ranges>')
            for name,n in counts.items():
                if name.startswith('Files '):
                    write('<table:database-range table:name="Filter_'+name.replace(' ','_')+'" table:target-range-address='+quoteattr("'"+name+"'.A1:H"+str(n+1))+' table:display-filter-buttons="true" table:contains-header="true"/>')
            write('</table:database-ranges></office:spreadsheet></office:body></office:document-content>')
        z.writestr('styles.xml','<?xml version="1.0"?><office:document-styles '+ns+' office:version="1.2"><office:styles><style:default-style style:family="table-cell"><style:table-cell-properties fo:wrap-option="wrap"/><style:text-properties fo:font-size="10pt"/></style:default-style></office:styles></office:document-styles>')
        z.writestr('META-INF/manifest.xml','<?xml version="1.0"?><manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.2"><manifest:file-entry manifest:full-path="/" manifest:media-type="application/vnd.oasis.opendocument.spreadsheet"/><manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/><manifest:file-entry manifest:full-path="styles.xml" manifest:media-type="text/xml"/></manifest:manifest>')
    return counts


def report(a,scan,rows,removal):
    cat={r['category']:r for r in scan['categories']}
    gi=lambda n:f'{n/1024**3:,.2f} GiB'
    sections=[]
    def add(h,*paragraphs):sections.append((h,list(paragraphs)))
    add('Result and audit boundary',
        'This consolidates the terrain audit and the completed C: and F: file scan for the author’s review. The usable core is not empty: exact F3 construction and integration, authored controls, accepted lake-depth bindings, registered plain/reference measures, and specific numerical/control/restart corrections remain valuable. The rejected three-family generators are not ready to replace that core. Production remains paused; no replacement architecture is adopted.',
        f'The fresh scan enumerated {scan["files"]:,} regular files, {gi(scan["logical_bytes"])} of logical bytes, beneath the project root and F:/LP-terrain. Every enumerated file has a retention disposition and reason. There are {len(scan["errors"]):,} recorded access/read errors and {len(scan["exclusions"]):,} explicit exclusions, primarily Git internals, links/reparse points and this running audit output. The ODS contains the complete enumerated roster, grouped totals, exact source-copy groups and all 48 prior approach assessments.',
        'Complete scan means complete enumeration of accessible regular files under the named roots, with the listed gaps. This is a non-atomic listing; final generated review artifacts are preserved separately. It does not mean every historical source line or terrain value was newly read, every dataset scientifically validated, every external path scanned, or every dynamic/manual consumer disproved. The retention review uses the prior extensive source and lineage work plus the targeted current checks. Unknown data is protected, not declared useless. This closes the present audit with explicit dispositions and uncertainties; it does not impose another unlimited evidence campaign.')
    add('What to keep and why',
        'Keep all specific author rulings, their verbatim source records, current carriers, geography registration, feature masks, vertical datum and numerical controls. The 1 October sheets are geography only; late-October rejected relief and old seafloor geometry do not regain authority through retention or resampling. Preserve raised cores, ruled blends and terrain patches, mandatory mega-river systems, divergent outlets, four lake stages, revised fjord openings and dry F4 valley, submarine trajectories, sills and cargo requirements.',
        'Keep the entire F3 recipe, not just its image, incision helper or noise fields. The 15 catalogued current sources and exact approved 883,343-byte terrain file were freshly checked in the preceding reuse unit. The rp118 receipt records a bit-exact replay; it was not rerun for this scan. The accepted sample remains a hybrid procedural construction with coupled banks, walls, submerged floors, uplands, convergence/raking corrections, an 8 km halo and protected samples. Its appearance approval is real and limited to that exact sample; it is not universal mechanical validation.',
        'Keep the existing rr46 ordinary-fjord integration. It calls the full carve/recut path and carries ownership, seams, revised-bank exclusions and signed controls. The saved fq48 receipt reports 876 of 3,287 indexed squares completed, three additional adjoining squares and 2,411 remaining. Those are historical values, not a new coverage census or acceptance of every product.',
        'Keep current district binding adapters, accepted/reserved plain masks, ruled terrain patches, level/rolling-plain measurements and the actual versioned producer dependency chain. district_carver still imports v130 and selects v153 on its network route. Old filenames are not proof of dead code. The generic LP map route computes bindings but explicitly refuses an unqualified height carve. A binding export is not district terrain completion.',
        'Keep accepted named-lake relative-depth payloads and current-stage bindings, plus northern and Saral-Carrand waterway/course/confluence builders and their tests. They embody work that must not be recreated while repairing unrelated terrain. They do not yet prove full swept-bend clearance, currents or powered cargo passage.',
        'Keep reference data according to demonstrated role: Boulder for the applicable fronts/canyons, qualified class examples and measured ranges, shore/fjord/bathymetry surveys, masks, licences and datum/registration evidence. Bare-earth DTM, canopy-inflated DSM, water, works and missing support remain distinct. A GPX trail, display RGB image or interpolated raster is not independent fine elevation evidence. The three tree-screened level-plain surveys retain their authored half weights; do not turn former library quotas back into production gates.')
    add('Useful experimental components and tests',
        'Keep the native terrain-history, finite-basin and lateral-state components as experimental software, with their focused tests and original failure witnesses. They preserve rock/cover/material coordinates, finite water and solid custody, fixed controls and restart state. Six core source/test files were preserved in commit 938d560cd. That unit’s combined 44 focused tests passed; it was not a full contract-suite, morphology or navigation validation.',
        'Current integration gap: _advance_water stores the finite-basin spill receiver, while NativeLandscape.route computes discharge on lower raw-bed neighbours without that spill graph. The component budget tests therefore do not demonstrate lake-throughflow discharge in the coupled terrain engine. This was a source-level finding, not a new numerical lake-network test.',
        'Older ph115 analytical cover/flux comparisons test integrated_column.cover, not the different NativeLandscape incision/transport law. Their independent ODE, relabelled-basin and split-flow test ideas are useful; their pass results cannot be transferred between solvers. Landlab installation and use of private SPACE helpers do not establish adoption or validation of the maintained public component.',
        'Keep numerical regression tests for specific defects, controls, physical metrics, raw drainage, finite storage, material contacts, seams and interrupted restart. A failed whole model can contain useful helpers: tf111.continuous imports terrain.forest; test_native_terrain_growth imports growth.erosion_step and topology. Deleting those complete files would break current consumers unless the small helpers are first separated.',
        'Correct the scope of readiness claims before using them as a gate. nh119/proof reports orientation_independent_coordinates after only checking a rotated initializer is finite and different. Its exact overlapping-crop checks establish a narrower result. No code was changed to weaken or silently upgrade that assertion.')
    add('What is superseded or has no unique continuation value',
        'The early coarse/global fields and rejected late-October LP relief are historical initialization or failure evidence, not usable final 50 m terrain. Retain author controls, registration knowledge and useful numerical fixes separately from obsolete generated heights. Nominal raster pitch or upsampling does not create effective landform detail.',
        'The tf111 preformed massif/Gaussian valley and growth approaches were superseded on the selected route. Its later fixed three-trunk hierarchy still produced repetition and large dry-hollow fills. The saved report itself states F3 quality was not met. The final failed comparison and the r4 missing-tributary witness remain useful historical evidence; these surfaces are not production seeds. Other rejected lv87/qr91/cd106/ad107 identities must remain excluded from propagation. Rejection does not prove every source function or every diagnostic payload has no value.',
        'Legacy geometric glacier/shore/volcanic recipes, reference grafting, harmonic fits and rendering terrain have bounded structural, reconstruction or display uses. Their existence does not demonstrate the claimed full physical history or finished district family. The 48-approach sheet states each retained value and limitation instead of treating all old code as either good or worthless.',
        f'Fresh full-file source hashes identify {scan["exact_source_duplicate_groups"]:,} repeated-source groups and {gi(scan["exact_source_redundant_logical_bytes"])} of logically redundant source-copy bytes. These are exact source-content duplicates within the bounded hash scope, not an automatically removable set. Historical source snapshots, alternate worktrees and pinned replay paths may still need individual copies or a deliberate canonical archive. Do not delete branches, dirty work or run source directories by hash count alone.',
        f'The scan identifies {cat.get("CACHE",{}).get("files",0):,} cache files totalling {gi(cat.get("CACHE",{}).get("bytes",0))}. Compiled/tool cache is a regenerable-removal candidate, not unique authored terrain state. Further removal is not approved. Before a cache batch, freeze its exact paths, verify it is not an exceptional pinned fixture/package requirement, and check live use. Do not build a new framework or spend substantial model effort to pursue trivial savings.',
        'Redundant document renders, repeated audit catalogs and temporary build databases have no continuing terrain-generation role once a final lossless record and reproducible builder are retained. They are lower priority than retiring bulky obsolete terrain after its controls and failure witnesses are separated. New scan work files are not silently removed under this observation.')
    add('Datasets and references that remain protected',
        'Published release, restart and VRT ownership is a separate dependency from source-code import. An older tile can still provide exact seam, fixed-stage, shelf or neighbourhood controls. A nominally successful publication can also remain visually unaccepted. Resolve active manifest ownership before deleting such data; preserve acceptance and source-role distinctions.',
        f'The scan classifies {cat.get("UNRESOLVED_DATA",{}).get("files",0):,} datasets, {gi(cat.get("UNRESOLVED_DATA",{}).get("bytes",0))}, without sufficient current or retirement binding as HOLD DATA REVIEW. This is a protective retention decision, not a claim that those files are all scientifically useful. The previous lineage work also retained explicit malformed/read/first-order-link gaps. Neither a complete file listing nor a parsed metadata record closes those gaps.',
        'That HOLD count is not the total remaining lineage uncertainty: many files within run/archive groups also lack a resolved active consumer. The per-file category describes a conservative retention role, not a completed scientific or dependency certificate. No group is deemed removable merely because it was classified as run evidence.',
        'The largest scanned stores are on C: project world_model/evidence at 167.08 GiB, rf1 intermediates at 152.85 GiB, and archive_s12_20260925 at 63.89 GiB. The LP_R04_20261025 evidence subtree alone is 31.50 GiB. Three old uplift field.bin scratch files account for 24.39 GiB. These figures identify where meaningful retirement review belongs; they do not authorize deletion. The rejected LP numerical heights are not current terrain, but some old trees still contain accepted relative lake depths, controls, source or unique witnesses. Keep those before retiring bulk output.',
        'Large terrain payloads were not globally rehashed or decoded. Source files up to 1 MiB were freshly hashed within a 1 GiB total read cap; D04 data duplicates were separately verified against both pinned identities and fresh byte comparisons. Same size, name or apparent coverage is not called an exact duplicate. Installed environments are retained until a supported replacement is identified; non-terrain worldbuilding, canon and artwork are outside cleanup authority.')
    add('Approved removals and current state',
        'D01/D02 removed 11 exact approved files totalling 84,610,008 logical bytes, retaining the reviewed ODT, builders and a verified lossless compressed audit record. D03 removed one explicitly approved phase checkpoint, 32,884,176 bytes, after preserving the matching physical state in restart.npz and explaining that old routing caches were different.',
        f'D04 now removed six byte-identical diagnostic TIFF duplicates, {removal["logical_bytes_removed"]:,} bytes, retaining the complete export_r2 package and both rounds’ receipts, different comparison images and sources. The historical export audit can use its existing folder override or recover the exact old paths from retained identical copies. The first D04 preflight stopped before removal because the worker used an incorrect owner-record parent; that path was corrected, fresh checks repeated, and the second run completed. Both outcomes remain recorded.',
        'Total approved D01-D04 logical removal is 128,762,913 bytes across 18 files. This is not an attributed measurement of physical free-space gain. No other files were removed, moved or truncated. No bulk source, reference, environment, worktree or terrain-tree removal is authorized by this report.')
    add('Next concrete removal proposal',
        'D05 proposes removing one abandoned staging file on C: under ChatGPT/world_model/evidence/il14/candidate_r1/out/journal/staging/terrain-_6dihmo0.npz, 1,186,423,906 bytes. A fresh complete streamed byte comparison and SHA-256 match the retained blobs/bb1ff25121be01db0dc0f8e15cb7421dea383658278bcb5da8201093458816e3.bin. The target and counterpart did not change during the check, and the candidate owner reports zero active processes.',
        'This journal has no observed commit-*.json records. The retained counterpart is an orphan content-addressed witness, not described as a committed checkpoint or accepted terrain. Keep that blob and all source, failure and owner records. Exact staging-path restoration remains possible by copy. D05 is not approved and was not removed. Whole-project/manual consumer absence and active GIS use have not been asserted. The separate cache category and large uplift scratch are review candidates, not additional executable deletion sets.')
    add('Why the work repeatedly failed',
        'The evidence supports repeated confusion between software success and the intended terrain product: hundreds of passing checks, exact exports and feasible drainage coexisted with visibly rejected landforms. Some reports overstated absence of conditioning or the scope of invariance. Useful corrections were real, but their bounded results were too often treated as broader readiness evidence.',
        'Complete successful constructions were not consistently preserved as the unit of reuse. Reusing F3’s fabric while replacing its valley hierarchy and coupled shaping did not preserve the approved construction. Multiple custom solvers, fitters and per-round wrappers made version/source/control relationships harder to maintain and multiplied work without establishing the missing family comparison.',
        'Repeated micro-calibration, source-bank quotas and exhaustive metadata/source bookkeeping expanded beyond the decision they could change. The original exhaustive-audit wording and broad physical-world goals exposed a scope tradeoff; failure to surface that tradeoff and obtain a bounded decision was an execution/planning failure. The author already corrected the bank and audit policy. This report does not reinstate those gates.',
        'F3 and Boulder are valid concrete detail/appearance references. They do not specify every law, coefficient, physical-history fidelity, seasonal predictive tolerance or fictional-material parameter. Those scientific ambitions need separate scoped requirements. This does not justify rounded/repetitive outputs, blame the author for the failures, or establish that the 50 m target is infeasible. No exact total model-usage waste, model-family ranking or intent to deceive is inferred.')
    add('Proposed continuation for author review',
        'First, preserve the complete useful core and reduce the active entry point to the current gates, accepted construction, current controls, the required three-family comparison and the small relevant test set. Keep experimental and rejected routes clearly historical. Do not begin another generator or reference campaign just to resolve the audit inventory.',
        'Second, compare complete existing implementations at the actual missing interface before choosing build versus adapt. Landlab/SPACE and the existing F3 composer are different kinds of assets; neither is a ready-made validated whole-world solution. State which terrain-family form and which water/control behavior the chosen composition must supply, then test that interface and its actual saved output. No engine or architecture is selected here.',
        'Third, restore a compact three-family morphology review against exact F3 and applicable measured references before any production expansion. Separate implementation, numerical verification, controls/hydrology, appearance acceptance and whole-region coverage in each status statement. Use the minimum reference/test set that can change the next decision; do not multiply universal quotas.',
        'Fourth, undertake cleanup only from a reviewed explicit set. The next safe category is regenerable caches or demonstrated duplicate payloads, subject to the documented exceptions. Historical source/path compaction and bulk terrain retirement require their own bounded dependency plan; do not undertake a speculative repository rewrite to save small files.',
        'The review decisions are bundled here rather than requested repeatedly: approve or reject a future named cache/duplicate cleanup set; choose the next implementation/adaptation scope and resource allowance; define any additional physical-history/seasonal validation beyond the required morphology; and eventually set loaded cargo draught/under-keel clearance. Those cargo values are currently null, while 5 m is an illustrative test. No value or new terrain ruling was invented during the audit.')
    add('External basis and limits of recommendations',
        'NASA Systems Engineering Handbook sections 2.4 and 6.8 distinguish verification from intended-use validation and make analysis proportional to decision uncertainty, cost and schedule. Applying that guidance here supports distinct readiness claims and bounded comparisons, not NASA-sized process overhead. https://www.nasa.gov/reference/2-0-fundamentals-of-systems-engineering/ and https://www.nasa.gov/reference/6-0-crosscutting-technical-management/',
        'Landlab describes interoperable tested components; SPACE states bedrock/alluvium budgets and analytical checks; Fill-Spill-Merge treats finite depression storage and spill connections. These are reasons to evaluate existing components and match independent tests to the implemented law. They do not validate the current custom solver or its fictional-world parameters. https://esurf.copernicus.org/articles/5/21/2017/ ; https://gmd.copernicus.org/articles/10/4577/2017/ ; https://esurf.copernicus.org/articles/9/105/2021/',
        'NIST AI 600-1 documents confident false output and source-checking concerns. Final SSDF 1.1 supports retained source/configuration, appropriate testing and root-cause correction. The author approved scoped use of both. This is no claim of formal compliance, and neither document certifies realistic landforms. https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf ; https://csrc.nist.gov/pubs/sp/800/218/final',
        'The earlier 49-record terrain/process bibliography and access limitations remain part of the evidence. Original-text gaps include Braun/Willett 2013, Tucker/Hancock 2010, one Badlands companion, Strahler 1952, optimal-channel-network originals, Dreybrodt 1996 and Hu 2024, plus some supplements/introductory subsources. Abstracts and related papers were not substituted as readings of inaccessible originals. No new literature acquisition was needed for this retention assessment.')
    add('Evidence and resource record',
        'Principal local evidence: the 48-approach failure/success registry; terrain-code, terrain-data and authored-geography reviews; the prior lineage and source-coverage catalogs; exact F3 preservation/replay; the current terrain-continuation and F3-reuse reviews; D01-D04 proposals/receipts; and the fresh scan roster, grouped assessment and source-duplicate catalog. The ODS gives file/group decisions and preserves the original approach-level wording. Evidence is dated; old test/coverage receipts are not re-described as fresh results.',
        'The complete-scan and packaging jobs use the existing owned launcher with four-CPU affinity, one native numerical thread, a 2 GiB memory ceiling and individual ceilings no greater than ten minutes. No terrain build, world-array decoding, new software installation, GPU or subagent was used. Scan outputs, failures, exclusions and observed resource results are retained. Word document conversion/visual QA is a separate small formatting step. Model/token use is not independently metered. Final review artifacts and reproducible source are preserved without changing the pre-existing production edits.',
        'The preservation set also records 54 existing experimental/historical Python source and defect-test files, 248,030 bytes, all matching their fresh scan identities. They are preserved without source-body edits or adoption of their generators. No new runtime test pass is claimed for that archival commit. Pre-existing production changes remain separate from this audit and are not silently merged into a ready-for-production claim.')
    text='Terrain assets audit and retention assessment\n1 December 2026\n\n'+'\n\n'.join(h+'\n\n'+'\n\n'.join(p) for h,p in sections)+'\n'
    (a.out/'ASSESSMENT.txt').write_text(text,encoding='utf-8')
    doc=Document(); sec=doc.sections[0]
    sec.page_width=Inches(8.5);sec.page_height=Inches(11)
    sec.left_margin=sec.right_margin=Inches(.8);sec.top_margin=sec.bottom_margin=Inches(.7)
    for name,size in [('Normal',10.5),('Title',21),('Heading 1',15)]:
        style=doc.styles[name];style.font.name='Arial';style.font.size=Pt(size);style.font.color.rgb=RGBColor(0,0,0)
        style.paragraph_format.space_after=Pt(6);style.paragraph_format.line_spacing=1.06;style.paragraph_format.widow_control=True
        if name!='Normal':style.paragraph_format.keep_with_next=True
    for border in list(doc.styles.element.xpath('.//w:pBdr')):
        border.getparent().remove(border)
    doc.add_paragraph('Terrain assets audit and retention assessment','Title')
    doc.add_paragraph('Consolidated review for the author\n1 December 2026')
    for heading,paragraphs in sections:
        doc.add_paragraph(heading,'Heading 1')
        for paragraph in paragraphs:doc.add_paragraph(paragraph)
    doc.save(a.out/'ASSESSMENT.docx')
    return sections


def main(a):
    assert declared.record()['declaration']['no_world_region']
    base=a.out.parents[1]; scan_dir=base/'scan_r1/out'
    scan=json.loads((scan_dir/'SCAN.json').read_bytes())
    removal=json.loads((base/'dfour_r2/out/D04-REMOVAL.json').read_bytes())
    large=json.loads((base/'duplicate_r1/out/D05-PROPOSAL.json').read_bytes())
    assert large['bytes_proposed']==1186423906 and large['byte_for_byte_equal'] and not large['approved']
    assert removal['status']=='COMPLETE' and removal['logical_bytes_removed']==11268729
    approaches=source_approaches(a.root)
    if a.out.parent.name.startswith('document_'):
        report(a,scan,approaches,removal)
        print('Final document rebuilt without repeating the inventory or ODS packaging.')
        return
    db=sqlite3.connect('file:'+str(scan_dir/'SCAN.sqlite')+'?mode=ro',uri=True)
    dup=json.loads((scan_dir/'SOURCE-DUPLICATES.json').read_bytes())
    groups=list(csv.reader((scan_dir/'GROUPS.csv').open(encoding='utf-8',newline='')))
    category_rows=[[r['category'],r['decision'],r['files'],r['bytes'],r['reason']] for r in scan['categories']]
    tables=[('Assessment',['ID','Asset group','Disposition','Keep or incorporate','Reason and value','Limit or removal condition','Evidence'],FINDINGS),
            ('Scan totals',['Category','Decision','Files','Logical bytes','Reason'],category_rows),
            ('Groups',groups[0],groups[1:]),
            ('Approaches',['Historical approach','Construction','Observed result or limit','Candidate disposition and retained value'],approaches),
            ('Code duplicates',['SHA256','Copies','Bytes each','Redundant logical bytes','Example location','Disposition'],
             ((r['sha256'],r['copies'],r['bytes_each'],r['redundant_logical_bytes'],r['locations'][0]['root']+':'+r['locations'][0]['path'],r['disposition']) for r in dup)),
            ('Gaps',['Root','Path','Issue'],((r['root'],r['path'],r.get('error',r.get('reason'))) for r in scan['errors']+scan['exclusions']))]
    for offset in range(0,scan['files'],400000):
        rows=db.execute('select root,path,bytes,kind,category,decision,sha256,hash_basis from files limit 400000 offset ?',(offset,))
        tables.append(('Files '+str(offset//400000+1),['Root','Relative path','Logical bytes','Kind','Category see Scan totals','Retention decision','Source SHA256 if checked','Hash evidence'],rows))
    counts=ods(a.out/'TERRAIN-RETENTION.ods',tables)
    assert sum(v for k,v in counts.items() if k.startswith('Files '))==scan['files']
    db.close();report(a,scan,approaches,removal)
    # Stream-parse the ODF package; no native calculation/features are claimed.
    with ZipFile(a.out/'TERRAIN-RETENTION.ods') as z:
        assert z.getinfo('mimetype').compress_type==ZIP_STORED
        for name in ('content.xml','styles.xml','META-INF/manifest.xml'):
            with z.open(name) as stream:xml.sax.parse(stream,xml.sax.handler.ContentHandler())
    result=dict(status='PACKAGE_CANDIDATE_REQUIRES_NATIVE_OPEN_CHECK',sheet_data_rows=counts,inventory_rows=scan['files'],approaches=48,
        source_scan='scan_r1',terrain_build=False,numerical_tests=False,native_spreadsheet_engine_check=False,
        oda_note='Standard ODF package authored directly because the bundled artifact API lacks ODS export. No formulas/native features required.',
        files={p.name:dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in a.out.iterdir() if p.suffix in {'.ods','.docx','.txt'}})
    (a.out/'PACKAGE.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('Consolidated assessment and complete ODS inventory built; rows:',scan['files'],flush=True)


if __name__=='__main__':dispatch(main)
