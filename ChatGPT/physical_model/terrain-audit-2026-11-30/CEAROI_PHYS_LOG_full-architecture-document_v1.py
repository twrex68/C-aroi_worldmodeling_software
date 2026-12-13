"""Author the source-backed ODT review through a disposable DOCX intermediate.

This is document work only. No terrain arrays are generated or interpreted.
Sources are cited at claim level; a published method does not validate its
proposed Cëaroi coupling. All new implementation choices remain for review.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT=Path(__file__).resolve().parents[3]
AUDIT=Path(__file__).resolve().parent
STEM='CEAROI_LP_TERRAIN_ARCHITECTURE_AND_DELIVERY_PLAN_2026-12-01'
SOURCES=[
('R01','Galin and colleagues 2019','A Review of Digital Terrain Modeling','Computer Graphics Forum 38(2), 553–577. DOI 10.1111/cgf.13657.',
 'https://doi.org/10.1111/cgf.13657',
 'Method survey and comparison criteria. It supports comparing procedural, simulated and exemplar-based routes; it establishes no winner for LP. The retained primary PDF was recovered from cold custody and its SHA-256 matched. Selected passages and prior audit annotations were consulted.'),
('R02','Hobley and colleagues 2017','Creative computing with Landlab','Earth Surface Dynamics 5, 21–46. DOI 10.5194/esurf-5-21-2017.',
 'https://esurf.copernicus.org/articles/5/21/2017/',
 'Primary framework paper. It supports component reuse and a common grid/field interface. That design rationale does not demonstrate compatibility with the present world controls, performance on this machine or author-approved morphology.'),
('R03','Shobe Tucker and Barnhart 2017','The SPACE 1.0 model','Geoscientific Model Development 10, 4577–4604. DOI 10.5194/gmd-10-4577-2017.',
 'https://gmd.copernicus.org/articles/10/4577/2017/',
 'Primary channel-evolution paper, with numerical implementation, analytical comparisons and limitations. Bedrock and alluvial sediment evolve together. Its channel-width and hydrodynamic limitations prevent treating it as a complete valley-geometry or navigation model. Relevant PDF sections 5 and 9 were checked.'),
('R04','Landlab development team','SPACE public implementation','Official source documentation and the locally retained Landlab 2.11.0 implementation.',
 'https://landlab.csdms.io/_modules/landlab/components/space/space.html',
 'The documented Space class rejects multiple-receiver arrays. Both Space and SpaceLargeScaleEroder contain that check in the installed 2.11.0 source. This is a concrete interface constraint, not a general prohibition on multi-outlet lakes or multiple-flow hillslope routing.'),
('R05','Campforts and colleagues 2020','HyLands 1.0','Geoscientific Model Development 13, 3863–3886. DOI 10.5194/gmd-13-3863-2020.',
 'https://gmd.copernicus.org/articles/13/3863/2020/',
 'Primary study of landslide and river/sediment interaction. Its deep-seated failure assumptions, simplified rupture geometry, missing shallow-failure behavior and calibration discussion limit transfer to canyon walls. It is evidence for a candidate mechanism, not a finished mountain carver.'),
('R06','Landlab development team','HyLands component coupling tutorial','Official documentation. Inspected coupling, routing and field sections.',
 'https://landlab.csdms.io/tutorials/landscape_evolution/hylands/HyLandsTutorial.html',
 'Documents SpaceLargeScaleEroder, BedrockLandslider and a router with separate channel and hillslope directions. The example supplies an integration starting point. Its initial surface, constants and depression handling are example assumptions that require separate consideration for LP.'),
('R07','Roering Kirchner and Dietrich 1999','Nonlinear sediment transport on hillslopes','Water Resources Research 35(3), 853–870. DOI 10.1029/1998WR900090.',
 'https://seismo.berkeley.edu/~kirchner/reprints/1999_29_Roering_nonlinear.pdf',
 'Primary field-calibrated argument for nonlinear transport on soil-mantled slopes. It supports selecting an appropriate hillslope law and checking its applicability. It supplies no general exposed-rock cliff law, planetary material coefficient or universal mountain shape.'),
('R08','Landlab development team','DepthDependentTaylorDiffuser','Official API and worked examples.',
 'https://landlab.csdms.io/generated/api/landlab.components.depth_dependent_taylor_soil_creep.hillslope_depth_dependent_taylor_flux.html',
 'Documents depth-dependent soil transport and timestep/stability options. It helps define a soil process adapter. Dynamic stepping prevents particular numerical failures; it does not establish realistic morphology, appropriate coefficients or negligible operator-splitting error.'),
('R09','Barnes Callaghan and Wickert 2021','Fill Spill Merge','Earth Surface Dynamics 9, 105–121. DOI 10.5194/esurf-9-105-2021.',
 'https://esurf.copernicus.org/articles/9/105/2021/',
 'Primary finite-storage/depression-routing work. It motivates retaining water in real depressions and accounting for overflow separately from terrain edits. It is not proof that the custom basin implementation, authored divergent outlets or sediment-discharge bridge are correct.'),
('R10','Campforts Schwanghart and Govers 2017','The TTLEM 1.0 model','Earth Surface Dynamics 5, 47–66. DOI 10.5194/esurf-5-47-2017.',
 'https://esurf.copernicus.org/articles/5/47/2017/',
 'Primary numerical-method comparison. It identifies numerical diffusion as consequential for transient incision and retreating features. This supports targeted timestep/resolution checks. It does not establish that TTLEM is the fastest LP implementation or compatible with every fixed control.'),
('R11','Fastscape development team','Fastscape model presets','Official model documentation and corresponding project source.',
 'https://fastscape.readthedocs.io/en/latest/models.html',
 'The documented sediment preset includes multiple-flow routing and separate bedrock/sediment behavior; the marine preset extends that model. The retrieved documentation is development-labelled. No current installation, authored-control integration, LP timing comparison or production suitability has been established here.'),
('R12','Zhou Sun Turk and Rehg 2007','Terrain synthesis from digital elevation models','IEEE Transactions on Visualization and Computer Graphics 13(4), 834–848. DOI 10.1109/TVCG.2007.1027.',
 'https://www.howardzzh.com/research/terrain/doc/terrain_TVCG2007_lowres.pdf',
 'Primary exemplar-based terrain method. Sketch guidance and matched terrain patches offer an alternative route to appearance. The authors distinguish that objective from geological accuracy. LP would still need control, drainage, material and seam checks. No implementation was run.'),
('R13','SideFX','HeightField Erode geometry node','Official product documentation, inspected for layers and controls.',
 'https://www.sidefx.com/docs/houdini/nodes/sop/heightfield_erode-.html',
 'Documents erosion masks, strata, bedrock changes, water and debris handling. It supports a commercial-tool alternative, while its options demonstrate why layer semantics matter. The document makes no assertion about a local licence, current installation, scientific validation or measured LP speed.'),
('R14','NASA','Systems Engineering Handbook fundamentals','Sections on verification, validation and cost effectiveness.',
 'https://www.nasa.gov/reference/2-0-fundamentals-of-systems-engineering/',
 'Engineering basis for separating conformance tests from fitness for intended use and for reducing risk before expensive expansion. The project applies those ideas proportionately; NASA supplies no geomorphological acceptance rule or prescribed review bureaucracy.'),
('R15','NIST 2022','Secure Software Development Framework version 1.1','SP 800-218. DOI 10.6028/NIST.SP.800-218.',
 'https://csrc.nist.gov/pubs/sp/800/218/final',
 'The already-authorized scoped software reference. Source review, testing, provenance and recurrence prevention are relevant practices. SSDF addresses software-security development; applying some practices to scientific defects is a project choice and does not constitute formal compliance.'),
('R16','NIST 2024','Generative Artificial Intelligence Profile','AI 600-1. DOI 10.6028/NIST.AI.600-1.',
 'https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf',
 'The already-authorized AI-risk reference. It supports checking AI-produced claims, evidence and uncertainty. It is not a terrain-physics standard, a validation certificate or a justification for more source bookkeeping than a decision needs.'),
('R17','GDAL development team','GeoTIFF raster driver','Official format/driver documentation.',
 'https://gdal.org/en/stable/drivers/raster/gtiff.html',
 'Format implementation reference for tiled raster delivery and metadata. It supports an open raster product alongside existing storage/restart controls. A readable GeoTIFF or valid checksum says nothing by itself about natural landforms or correct world coordinates.'),
('R18','British Geological Survey','Erosion','Government geological-process overview.',
 'https://www.bgs.ac.uk/discovering-geology/geological-processes/erosion/',
 'Introductory context for multiple erosion agents. It supports broad process coverage, while parameter choices and numerical laws require the more specific research and software references. It is not used to infer quantitative rates for this world.'),
('R19','Šťava Beneš Brisbin and Křivánek 2008','Interactive Terrain Modeling Using Hydraulic Erosion','Eurographics/SIGGRAPH Symposium on Computer Animation, 201–210. DOI 10.2312/SCA/SCA08/201-210.',
 'https://cs.purdue.edu/homes/bbenes/papers/Stava08SCA.pdf',
 'Primary graphics method coupling layered terrain, erosion/deposition and bank slippage. It gives a relevant alternative mechanism and boundary-exchange example. Its interactive GPU demonstration does not prove geological accuracy, planetary extent, present-machine throughput or compliance with authored lake controls.'),
('R20','Schott Galin Guérin Paris and Peytavie 2024','Terrain Amplification using Multi-scale Erosion','ACM Transactions on Graphics 43(4). DOI 10.1145/3658200. Author release and prior audit record G08.',
 'https://github.com/H-Schott/MultiScaleErosion',
 'The primary author page identifies a multi-scale erosion/amplification method. The released code documents Windows/Linux builds and OpenGL 4.3 compute shaders. Its GPU, fixed-control, finite-basin and regional-boundary suitability is untested here. Primary publication metadata: https://perso.liris.cnrs.fr/apeytavi/website/publication/hal-04565030/ . No GPU run, build or local performance result is claimed.'),
]


def blocks(text):
    return [('p',' '.join(p.split())) for p in text.strip().split('\n\n') if p.strip()]


PAGES=[]
def page(title,text='',extra=()):
    PAGES.append((title,blocks(text)+list(extra)))


page('Recommendation and review purpose',"""
I recommend a constrained hybrid terrain pipeline: preserve the complete approved F3 construction, reuse current world controls and storage, and evaluate established surface-process components through a small interface. Terrain families receive distinct regional structure and formation recipes. LP is the first integrated benchmark. Wider production follows demonstrated landforms and working contacts.

This is a conditional engineering recommendation. No comparative LP benchmark establishes that Landlab is fastest or that the proposed coupling will meet the required fidelity. Its initial advantage is existing installation, accessible component implementations and a documented rock/sediment coupling. Fastscape is a credible alternative, particularly where its multiple-flow sediment formulation reduces integration work. The choice must survive a bounded proof and actual terrain comparison.

The next terrain product remains the three-family comparison already requested: canyon and mesa country, sharp mountains/front range, and hill to plain, at native 50 m land spacing. Floors, walls, ridges and adjoining ground must work together at the approved F3 level of detail. Boulder terrain is a reference for applicable mountain-front and canyon roles. A software pass, smooth target or diagnostic export does not complete that deliverable.

The approved F3 example is preserved with its full recipe and exact input/output identities. Its procedural fabrics and recorded local hollow repair are part of that history. F3 supplies a successful construction and an appearance standard; it is not evidence that every operation is physically derived or transferable to all classes. New class methods must demonstrate their own suitability. [P01]

This report explains architecture, class recipes, implementation order, LP acceptance, resources, alternatives and weaknesses. It separates project evidence, published method evidence and proposed design inferences. The cleanup is complete and is not reopened here. No terrain build, numerical experiment, new installation or carver implementation was performed to prepare this document.

Two decisions are requested: whether the hybrid construction objective matches the author's intended level of physical explanation, and whether to release the bounded first implementation increment. Specific terrain rulings, cargo dimensions, reference-bank policy and the F3 standard remain settled. The author retains authority over new physical assumptions and terrain acceptance.
""", [('note','Prepared by Codex for the project author on 1 December 2026. Status: proposal for review. This expands the earlier seven-page architecture without granting a production release.')])

page('Goals and the first full LP benchmark',"""
The product goal is usable, realistic terrain across the authored world, with LP as the first full demonstration. Speed means reducing time to accepted, reproducible terrain. Accuracy includes geographical fidelity, meaningful geomorphology, numerical behavior and honest evidence about unresolved physics. Dense samples, completed scripts and acquired reference area are intermediate facts.

The proposed LP benchmark covers the current authored LP land and inland-water domain at 50 m, its associated islands and complete coastal contacts. The inherited production objective also includes Libera and Kunis, the remaining continental shelf at 250 m to its break, and deep basins at 1 km. These marine resolutions remain distinct from the land requirement. This report does not silently authorize a global 50 m seabed. Existing attempt and final sea-polygon holds survive. [P07]

The legacy inventory contains 105 district instances and 12 class names. It is a starting index, not the final authoritative coverage mask. Later maps, subclasses, overlays and individual rulings govern actual assignment. The old production manifest even retains a 25 m planning value; current author-approved 50 m land scope supersedes that historical value. The preflight must inspect the selected run's effective inputs rather than trust an old manifest wholesale. [P04, P07]

Completion requires an explicit domain denominator, no unexplained missing terrain, resolved ownership at contacts, correct land/bed/water semantics, and reviewable native output. Each accepted area must retain its construction, controls, software identity and restart. A changed district must be reproducible with its affected neighbors and derived outputs. Hydrology and climate dependencies are updated where the terrain change invalidates them.

The first three-family comparison is an early quality gate within that benchmark. It is deliberately smaller than LP and cannot establish regional coverage or full-world scalability. Conversely, a successful regional drainage calculation cannot establish the quality of mountain walls, mesa remnants or fjord banks. Acceptance records must keep these claims separate.

The terrain representation is a height field. At 50 m it must depict convincing resolved landforms, but it cannot explicitly represent every small overhang, cave or individual boulder. That limitation does not excuse repeated patterns, broad artificial flats or rounded crests spanning many cells. Visual assessment must show physical scale and the underlying elevation surface, not only attractive lighting.
""")

page('Project evidence and actual readiness',"""
The retention audit established what is useful to continue. It did not validate a complete terrain model. The following evidence is sufficient to choose a bounded next step, while leaving important scientific and integration questions open. [P01–P06]
""",[
('table',(['Retained work','Evidence and present role','Limit on the claim'],[
['Complete F3 construction','Catalogued sources, inputs, exact accepted output and prior replay evidence. Keep the full bank, relief, integration and recut route.','Exact example approval; no automatic approval of descendants or other classes.'],
['Bindings and controls','Current authored overlays, registration, lake stages/beds, required rivers, ownership and registered plain forms.','A valid binding is not carved terrain; some generic height dispatch remains held.'],
['History and basin helpers','Persistent bedrock/cover state, finite water/solid accounting and focused regression cases.','Experimental reduced models; finite-basin spill routing is not yet the fluvial discharge graph.'],
['Waterway builders','Signed cross sections, relative lake-bed ownership and northern confluence/turn surfaces.','Complete banks, swept bends, currents and powered passage are not proved.'],
['Existing infrastructure','Checkpoint journals, saved-output checks, owned execution and production storage.','Working infrastructure cannot confer scientific or appearance acceptance.'],
['Reference evidence','Boulder role acceptance, other retained class examples, masks and registered ranges.','Role, datum, canopy/works and scale restrictions still apply. No universal collection quota.'],
])),
('p','Two different retained results each contain 23 tests: the native-history/basin test log and the later affected waterway/quality/construction suite. These are distinct scopes. Their passes protect stated software properties. The latter was a working-tree pass with pre-existing dispatcher edits, not a fresh full-suite or publication attestation. No new test pass is claimed in this report. [P05, P06]'),
('p','The cleanup completion record reports 38,402 files and 81,992,190,249 logical bytes in verified cold custody, with current controls and dependencies protected. That is custody evidence. It supplies no additional terrain quality or physical validation. Historical failures remain accessible for diagnosis and regression, with retired surfaces excluded from reuse as accepted seeds. [P06]'),
('p','The new operator coupling, canyon-wall recipe, sharp-crest behavior, fixed-stage lake exchanges and full-LP scaling remain unproved. Those gaps determine the implementation order below.')
])

page('Architecture and information flow',"""
Use one orchestration route and one owned state, with replaceable process components. Existing dispatch and bindings remain the entry point. The new work is a narrow adapter plus family recipes, not a parallel storage system, a new obligation registry or another general-purpose terrain engine. The component-framework rationale is supported by Landlab's published design. [R02]
""",[
('figure','architecture.png'),
('p','The diagram is a proposed dependency structure, not an implemented coupling. Authored controls are applied as boundary/ownership conditions. Process steps update material and water state; routing responds to the changed ground. Regional exchange and saved-output checks connect districts before products are promoted.'),
('p','An operator changes only its owned quantities. For example, weathering transfers rock to mobile cover, incision produces or transports sediment, and lake storage transfers water. A common ledger accounts for external forcing and export. Sharing a field name is insufficient: units, cell area, active masks, boundary meaning and update order must also match.'),
('p','Keep the no-new-operator route and exact F3 construction available as controls. A new component receives no acceptance from an approved ancestor. Once an actual new form is approved, commit the working construction and bind that decision to its saved output before extending it to more districts.')
])

page('Regional structure and governing processes',"""
Regional construction supplies coherent uplift, structural orientation, material contacts, major divides and receiving levels. It uses authored positions and current world controls. Original mountain cores rise with the regional base where required. Lithological contrasts follow material position through displacement and erosion; they must not become arbitrary horizontal bands attached only to current absolute elevation.

This is a reduced construction model. It does not claim to reconstruct one unique geological history. The terrain-method review provides a useful comparison framework for author control, landform range, scale, realism and cost. The project inference is to combine explicit control with appropriate mechanisms, then test the resulting terrain. [R01]

The proposed episode applies uplift/forcing, weathering and hillslope transport, runoff and finite storage, channel incision/transport, applicable slope or bank failure, and renewed routing. Floors, walls and divides share the evolving surface. Only authored major systems and protected features are prescribed; fine tributaries are free to reorganize.

Keep the broad regional context during refinement. A fine tile needs meaningful incoming water/sediment and receiving levels from outside its stored extent. An 8 km F3 construction halo is evidence for that recipe, not a universal radius for every watershed. Test two extents and shared areas before selecting the context required by another family.

Small-scale heterogeneity can be a documented material or forcing assumption with physical units and a stated spatial scale. Stochastic events can be justified by a selected process model. Neither constitutes permission to add an arbitrary final height texture or to keep a fixed fine dendritic template while repeatedly deepening it. The pre-process structure and the post-process terrain should be saved once for comparison.

Ice, wind, waves and weathering enter where their class and history require them. BGS provides the general process context, while specific numerical methods need narrower evidence. F3's existing glacial construction stays available. This initial implementation does not select a new full ice-dynamics or aeolian solver. A class requiring an absent mechanism remains an explicit gap rather than being passed through a generic fluvial carver. [R18]

Use prescribed, versioned forcing scenarios where the current world model is incomplete. This avoids making the first terrain product depend on a new full atmosphere or tectonic-history simulation. Proposed coefficients or world-specific material behavior must be documented and reviewed at the required authority boundary.
""")

page('Physical components and their limits',"""
The proposed channel candidate is the public SPACE family. It is relevant because it evolves bedrock and alluvial cover together and gives sediment a defined accounting role. Its published analytical comparisons support evaluating that formulation. They do not establish the final appearance, lateral valley width, currents or complete canyon morphology. [R03]

For rock failure, use the documented BedrockLandslider/SPACE coupling as the first candidate to evaluate. The primary HyLands study concerns interactions among deep-seated slope failure, sediment supply and rivers. Its simplified rupture geometry and omission of shallow soil–rock-interface failures limit transfer to detailed walls. It does not settle cap retreat, joint-controlled cliffs or every sharp crest. [R05]

The Landlab tutorial already separates single-direction fluvial routing from multiple-direction hillslope redistribution. That is a useful existing integration pattern. Its example constants, initial roughness, boundary assumptions and depression handling are not world controls. Start from the documented component interface, then prove the parts that conflict with LP. [R06]

For soil-mantled ground, nonlinear, depth-dependent transport is a candidate alongside weathering. Field work supports nonlinear soil transport under relevant conditions; it does not justify smoothing exposed rock with the same law. The documented diffuser also makes timestep stability a practical concern. Select the operator by material and process role. [R07, R08]

SPACE does not supply freely evolving channel width or full bed/bank hydrodynamics. Therefore the existing authored width/depth geometry and a demonstrated bank/wall construction remain necessary. It would repeat the earlier failure to expect a longitudinal incision law alone to produce natural three-dimensional valley shapes.

The narrow interface proof must also establish how public erosion components treat protected internal nodes, water masks and material contacts. Preserve a fixed control during the update or account explicitly for the correction it requires. Silently resetting heights after erosion would hide a source or sink of material and could preserve appearance while invalidating the ledger.

Select the exact installed component variant before writing the adapter. Space and SpaceLargeScaleEroder both reject multiple-receiver arrays in the retained Landlab 2.11.0 source. Relevant component directories are present. Presence is not a fresh import test, execution proof or benchmark. Current online documentation and installed behavior must be reconciled at the interface, without a new installation by default. [P08, R04]
""")

page('Water storage sediment and fixed controls',"""
Hydrological integration is the highest-priority interface risk. In the retained NativeLandscape, the finite-water update and the fluvial routing/discharge calculation are separate paths. A stored spill receiver therefore cannot be assumed to carry its water and sediment into the channel-evolution calculation. The adapter must make that connection explicit and avoid counting the same water twice. [P03]

A finite basin receives a known amount of water, stores what fits its current topography, and transfers overflow through actual permitted connections. An authored fixed-stage lake is also a boundary condition: maintaining its stage may imply an imposed exchange. That exchange must appear in the budget. A fixed water surface does not itself prove that the regional forcing would sustain it.

For a divergent lake, define every permitted outlet, its receiving reach and the split of transferred water and sediment. Sum the outlet fluxes against the actual available transfer. Reconverging branches must not duplicate upstream supply. Preserve authored outlet geometry even if a chosen channel operator routes one receiver per node. A single-direction channel calculation does not justify deleting a second lake outlet.

Fill–Spill–Merge provides the literature basis for explicit storage/overflow instead of indiscriminate pit removal. It is not a drop-in proof of the custom lake or multi-outlet interface. Likewise, the stock priority-flood configuration in a tutorial must not silently drain an authored closed basin or breach a protected sill. [R09]

Maintain distinct terrain surface, submerged bed and water-stage fields. Lakes retain accepted relative depths under their individual assigned stages. The current D-109 profile specifies Osul 853.440 m, Wuran 874.776 m, Carrand 914.400 m and Saral 1280.160 m, with their respective shore-ring controls. Near Saral, the separate high-plain reference is 4800 m; it is not a lake level or a uniform orange-belt elevation. Preserve the stored controls and unit meanings. [P02]

The signed mega-river systems must exist along their authored courses, with organic local variation and generated tributaries. Their routing is coupled to surrounding grades and divides. Legacy pilot sink assignments are not a new immutable drainage plan for all LP. Local noise must not displace these systems or replace their required origins and coastal destinations.

Existing cargo widths/depths remain construction controls: the narrowest Saral–Carrand connector is over 1 km wide, and the broader northern system remains larger. Detailed vessel clearance, currents and powered round-trip analysis follow hydrology carving. A 50 m cell is not a resolved model of a 30 ft vessel. Preserve the route requirement without promoting the illustrative 5 m trial into a build gate.
""")

page('The first terrain families',"""
The three-family comparison is the first test of the proposed architecture's usefulness. Build regional structure, connected floors, walls, ridges and transitions together. Use the same physical viewing scale for candidates and references. This requirement preserves the author's previously chosen review format.

Sharp mountains and front range need structural crest continuity, realistic flanks, headwater hierarchy and canyons that reach through the first mountain layer to the front plains where required. Compare the applicable mountain-front and canyon roles with the accepted Boulder elevation reference. An available trail track is not a substitute for the elevation source. Boulder does not calibrate every glacial-alpine feature.

Canyon and mesa country needs explicit resistant caps and material contacts, with incision, sediment evacuation and a justified wall-retreat/failure mechanism. Preserve irregular remnants and coupled side valleys. The unresolved task is a defensible wall-and-crest recipe, not merely a narrower channel profile. Layered erosion and bank slippage have published graphics precedents, but their local assumptions and demonstration scale cannot be transferred untested. [R19]

Hill-to-plain terrain needs weathering/cover behavior, tributary integration and gentle receiving grades. The registered level-interior and rolling-plain forms remain separate. Retain the existing measurement definitions, accepted sample weights and exclusion rules. Do not increase roughness to make a level plain look as visually busy as a fjord or mountain.

Use the complete F3 construction for the fjord control and the existing fjord production route. It combines more than dry-wall incision: authored network geometry, protected wet areas, banks, surrounding relief, context, ownership and recutting matter. Preserve its revised openings and branch rules. F3 is both an exact accepted example and a demonstration that an integrated local landform can meet the stated quality.

The review should expose repeated forms, artificial raking, rounded crests, disconnected headwaters, broad dry fills, unnatural confluences and contact artifacts. Matching a slope histogram or Hurst range cannot answer those questions. Numerical measurements are useful alongside inspection, particularly when they identify the scale and cause of a discrepancy.

If a class still fails, preserve one representative failing output and the responsible recipe. Make a diagnosed correction within the agreed bound. Two failed fixes require a check with the author before expansion. A different library name or a new random seed is not itself a diagnosis.
""")

page('Remaining LP classes and marine contacts',"""
The older LP inventory provides the following planning vocabulary. Current overlays, subclasses and rulings govern actual use. This list prevents the first three families from being mistaken for a complete LP class implementation. [P04]
""",[
('table',(['Legacy role','Construction and integration obligation'],[
['D01 alpine or branching massif','Structure, exposed-rock relief and connected catchments; glacial roles need their applicable method.'],
['D02 collision front and hinterland','Resolve front and hinterland as different structural roles; preserve current facing and contact rulings.'],
['D05 rounded dissected uplands','Cover, slope transport and connected drainage without a repeated tree stamp.'],
['D06 basin and range','Fault-related relief, basin storage and permitted outlets; avoid forcing all basins open.'],
['D07 rift corridor','Preserve depressed seabed/rift boundaries, transitions and southern grading into plains.'],
['D08 plateau and escarpment','Material contrasts, cap continuity, retreat and connected valleys.'],
['D09 plain','Use current level/rolling subclasses and their actual gradients, texture and river roles.'],
['D11 mountain-front piedmont','Join mountain outlets to fans, receiving valleys and plains with conserved transfers.'],
['D13 lake-rich lowland','Keep local basins, stages and drainage meaningful; do not flatten them to one pool.'],
['D15 fjord coast','Use the retained F3-based integration and authored branch/mouth controls.'],
['D16 rocky coastal mosaic','Construct coherent shore relief, islands and nearshore transitions.'],
['D17 river-mouth or lake margin','Join incoming river, shore grade, bed and receiving water under their distinct controls.'],
])),
('p','Raised LP-1 is an overlay of regional uplift and authored landforms, not a universal replacement class. Raise the original cores with the base, retain fixed lake beds/stages, build connectors and grade outward into the high plains and neighboring terrain. The yellow uplifted plain, orange high plains, depressed rift and overlapping northern fjord country remain distinct.'),
('p','Preserve the five plain blends, eight individual block rulings, the LP-F4 inlet ending in a dry inland glacial valley, and the two offshore outcomes: northern blending into the shelf, southeastern remaining deep to the shelf edge. Earlier 22–24 km carving is an existing reach, not an automatic final valley length.'),
('p','Complete islands, shorelines, Libera/Kunis and shelf/basin contacts through the same ownership and exchange machinery. The five eastern coastal joins require views of actual land and sea, with neighboring context. Each additional process gap is attached to its mapped class or contact; it does not trigger another universal reference-bank prerequisite.')
])

page('Implementation increments and critical path',"""
Stage A is complete: preserve successful construction, retire failed whole-model terrain inputs, compact approved history and maintain active continuation records. The new critical path is process compatibility, actual class morphology, cross-class contact behavior, and then regional coverage. Source bookkeeping is no longer a prerequisite workstream.

Stage B implements one narrow adapter with existing state and documented public components. Its manufactured cases cover a channel with known supply, finite storage with overflow, and an authored two-outlet lake. Verify units, water/solid transfers, internal controls, receiver updates and interrupted restart. Reuse existing tests where their assumptions still match. One initial owned execution is limited to 600 seconds, four CPUs and 4 GiB. This small proof is an interface result, not the terrain deliverable.

Before or within that increment, specify the rock-wall and cap-retreat mechanism to be tried. BedrockLandslider may supply a relevant component, but deep-seated failures alone do not describe fine canyon retreat. Reuse the retained material/lateral work where justified, or identify the missing public mechanism. Do not launch a broad search or grow another whole solver merely to fill an undefined step.

Stage C constructs and refines the three comparison families at 50 m using coherent regional inputs. Save the necessary pre-refinement input as a control and compare it with the process result. This adds no second engine. The coupled result must improve the actual landforms while preserving rulings. Submit the three actual terrain products together with F3 and appropriate retained references.

After a small measured execution, state the real comparison footprint, expected memory, disk output and runtime. A large long-history run needs that evidence and the author's required approval. No full-LP ETA is defensible from installation, small analytical tests or archive throughput.

Stage D joins accepted families across a representative real contact, carrying actual river/lake levels, material and receiving routes. Test the shared area on two extents and a changed dispatch/restart order where those can affect results. The existing native join is drainage evidence to reuse; its unqualified structural morphology does not become an accepted terrain starting surface.

Stage E expands by mapped contacts and class readiness through LP-1, remaining districts, fjord branches, islands and the eastern coastal joins. Stage F completes the full LP benchmark and affected hydrology/climate and marine handoffs. Author-approved working recipes and their actual outputs are committed before each expansion. Other continents follow after LP demonstrates the pipeline, with new classes handled when their mapped region needs them.
""")

page('Definition of LP completion',"""
The LP benchmark must answer whether the method can deliver the full required product, not whether it can repeatedly produce one good panel. Record the exact current land/water domain, ownership, resolution policy and selected controls before coverage measurement. Proposed completion evidence follows.

Coverage and control: all in-scope LP land/inland-water cells have a declared owner and valid final product at the required spacing. Identify every exclusion and boundary. Authored terrain assignments, stages, beds, main river courses and protected features survive saved-output readback. The denominator and its source identity are included, so completion percentage cannot change through an unnoticed mask substitution.

Landform fidelity: accepted class methods appear in their actual mapped instances with believable transitions. The three-family decision remains an early approval, followed by review of new classes and significant contacts. The full product has no unexplained repeated stamping, broad artificial fill, obvious grid-directed raking or isolated smooth targets where detailed terrain is required.

Hydrology and material consistency: required receiving connections remain open, legitimate closed basins remain legitimate, divergent outlets are represented, and external water/solid exchanges are recorded. The long-timescale terrain flow proxy is not presented as a resolved prediction of velocity or navigable currents. Detailed cargo analysis occurs after carving as directed.

Coasts and marine handoff: the revised fjord passages, sills, stages, offshore-valley outcomes, island straits and five eastern joins are integrated with surrounding land and receiving sea. Offshore data uses its separate authorized resolutions. Older diagnostic seabed values do not silently become controls.

Reproducibility and change propagation: a fresh worker can reconstruct a selected accepted district and affected contacts from retained source/configuration and restart. A height or shoreline change identifies dependent water, drainage and climate products that must be recomputed or marked stale. It does not leave an old derived layer labelled current.

Review and release: the author sees an LP overview plus native-scale family/contact views, with precise labels for terrain surface, bed and water stage. Acceptance applies to identified saved outputs and construction. Attempt 27, final sea-polygon publication and any larger resource release retain their specific holds until separately resolved.

Publish one short status distinguishing implemented code, affected software tests, numerical behavior, reference applicability, author appearance approval, integration and actual coverage. Each missing condition remains an explicit gap. NASA's verification/validation distinction supports this separation; it supplies no terrain-specific acceptance threshold. [R14]
""")

page('Performance storage and resource strategy',"""
Optimize time to accepted LP terrain. Initial measures should be accepted class/contact area per owned runtime, time spent correcting a known failure, peak memory, bytes retained and the cost of reproducing an edit. Lines of code, tests passed, acquired reference area and number of experiments are poor production-speed measures.

Reuse complete solved construction and existing bindings, state custody and readback. Keep the optional new operator path small. Avoid executing every physical agent everywhere or requiring an exact geological chronology before any terrain can be delivered. The target is a defensible reduced construction with realistic results under authored constraints.

Develop regional structure and transfer conditions at the needed context scale, then refine the native field. Coarser context saves work but cannot manufacture observed 50 m detail by interpolation. Generate and check the resolved fine structure where required. Reuse unchanged regions and invalidate actual dependents, instead of rebuilding all LP after every local edit.

Working memory is measurable. A 1024 by 1024 float64 field occupies exactly 8 MiB; twenty such fields use 160 MiB before masks, routing arrays, solver objects and copies. This arithmetic is an illustration, not a worker memory estimate. Multiple-receiver graphs, sorting and sparse matrices can dominate. Measure the selected component's actual peak and temporary allocations.

Report cold import/compilation separately from steady work. Measure native cells, process steps, routing, read/write and compression time. Compare a normal and a smaller timestep where transient shape is sensitive. Use two context extents for boundary dependence. Do not turn a convergent implicit solve into a claim that an arbitrarily large physical episode is accurate; TTLEM demonstrates why numerical diffusion matters to retreating features. [R10]

F:/LP-terrain remains the authorized production location up to 1 TB. Keep final terrain/water tiles, drainage controls and necessary restart data; regenerate ordinary temporary work when allowed. Reuse the existing store and journals. Retention, compaction or removal of new historical originals still follows the author's rules. The completed archive pass does not grant a new blanket deletion policy.

Aggregate CPU and RAM remain about 30% each. The existing owned defaults are at most four CPUs, 4 GiB and 600 seconds per job, with native numerical threads constrained. GPU use requires separate authority. Larger allocations, long runs and substantial model/token work need a justified scope and approval. These limits guide the smallest useful implementation and measured scale step; they do not substitute for a whole-LP cost estimate.
""")

page('Verification reference use and author review',"""
Use independent expected outcomes where possible. The channel/basin interface cases must distinguish storage from flow, transfers from duplicated supply, and prescribed boundary forcing from spontaneous behavior. Check actual saved arrays and restart, because an in-memory result can differ from the delivered product.

Existing regression cases preserve lessons about simultaneous deepening, stale beds, material exposure, finite sediment, basin precision, control protection and restart. Reuse only the cases whose law and assumptions match the new operator. A test copied from the previous solver can protect its former assumption rather than the intended physical behavior.

Reference comparisons use the same physical scale, eligible support, units and clearly stated terrain role. Keep bare-earth elevation separate from canopy-inflated surfaces, works, water and uncertain data. Preserve accepted survey weighting and registered ranges. Resampling creates a comparison grid; it does not create missing source detail.

Boulder is useful for the accepted mountain-front/canyon roles. F3 provides an accepted fjord construction and quality example. Neither supplies every plateau, glacial, lowland or coastal calibration. Add a reference only when a specific comparison exposes a consequential gap; use the retained bibliography and data first. Library count/continent/area targets remain long-term collection goals.

Review elevation, bed, water, hillshade and drainage together with a physical scale, location, class assignment and reason for review. An overview should locate the native patch in its actual terrain. The coastal package must include the shoreline and neighboring land/sea. A rectangle of texture or vectors on an Earth basemap cannot communicate that review.

Diagnostic measures can locate errors in slope, relief, valley width/depth, crest continuity, tributary hierarchy and boundary transfers. They do not award morphology acceptance. Test the possibility of a plausible metric result with a visibly poor arrangement. Use the author's actual three-family review to decide whether the product meets the articulated fidelity.

Numerical checks and limited sensitivity work support the mechanism and coupling. Author inspection assesses the intended terrain product. Their responsibilities overlap but remain distinct. Scoped NIST practices support source review, provenance, executable testing and honest AI-output claims. They do not certify the terrain or make every software-security practice a mandatory geomorphology workflow. [R15, R16]

For viewing, deliver open raster products with correct georeferencing, band descriptions and NoData, alongside existing restart/manifest controls. GeoTIFF supports that delivery; file validity alone does not establish datum or surface correctness. Precomputed tile statistics/overviews and a documented review view can avoid another ambiguous full-VRT display exercise. [R17]
""")

page('Criticisms and failure risks',"""
The strongest criticism is that the proposal may still require too much integration before improving visible terrain. The response is a narrow adapter and a class recipe that must demonstrate a real gain against its saved input and applicable references. If code growth, configuration or coupling dominates while appearance remains poor, stop expanding the framework and use the alternative decision process on the next page.

Second, process models can converge to bland, unrealistic or strongly initial-condition-dependent terrain. Regional forcing/material structure and appropriate mechanisms must explain the result. Initial-condition checks should reveal persistent arbitrary stamping, while recognizing that real structural organization and drainage reinforcement can persist. A demand that every initial trace disappear would also be physically unjustified.

Third, the chosen river model can leave lateral geometry unresolved. This is a substantive limit, not a cosmetic task. Width/depth controls, class-specific cross sections, bank response and wall/crest construction need direct evidence. Adding global smoothing to eliminate artifacts could destroy the very sharpness and relief being sought.

Fourth, material and forcing parameters may be weakly constrained or physically incompatible with world-specific properties. Document their source, units, purpose and sensitivity. Distinguish effective construction parameters from measured material constants. Do not transfer Earth gravity, rainfall, time units or strength defaults merely because a tutorial uses them.

Fifth, a statistically sampled landslide component may create event-shaped artifacts or inappropriate large failures. Limit it to its supported role. The detailed wall/cap mechanism and its interaction with sediment evacuation remain unresolved until demonstrated. Accepting deep-seated landslide behavior cannot validate small wall failures or glacial form.

Sixth, regional decomposition can create altered watersheds and visible seams even when edge heights match. Require coherent outside context, incoming fluxes and receiving routes. A locally valid tile is not enough. Two-extent comparisons and actual contact tests target that risk without repeating every historical join.

Seventh, metric calibration can overfit a small bank and conceal incorrect arrangement. Preserve reference roles, hold back an appropriate retained comparison when available, and evaluate the actual terrain. More sources or more precise thresholds do not automatically improve that decision.

Finally, the hybrid objective can be misunderstood. It aims at physically informed, controlled and reproducible 50 m terrain. It is not currently a validated reconstruction of every tectonic, ice, wind and water episode. If the latter is required, the architecture and resource plan must change explicitly. This is the principal scope decision for the author, not a claim that a procedural result proves its imagined history.
""")

page('Alternative approaches and switching criteria',"""
Retain genuine alternatives. The recommendation is a preferred first trial under current circumstances, not an empirical ranking of engines on LP. Evaluate an alternative only against the same authored constraints, physical-scale terrain and resource measurements. No parallel multi-engine campaign is included by default. The field review's method categories help structure that comparison. [R01]

Direct extension of F3 and existing carvers has the lowest loss of approved construction and can give strong feature control. Its weakness is transfer to different terrain families and weak physical interpretation of procedural operations. Use it as an exact fjord baseline and a candidate for well-understood construction roles. Prefer a bounded extension where it already demonstrates the required form; require evidence for a new class.

Fastscape is a credible process-engine alternative. The documented sediment preset includes multiple-direction routing and separate rock/sediment behavior; that could reduce one coupling mismatch. It still needs a versioned installation, control/finite-lake integration and an LP comparison. Its documentation's development label and advertised features are not a current-machine speed result. Consider a bounded alternative proof if Landlab cannot preserve the required interface or has a demonstrated cost problem. [R11]

TTLEM and related numerical methods are relevant where transient incision or moving features lose shape through numerical diffusion. Their published comparisons make them useful method references and potential components. They do not eliminate the class-construction, controls or integration work, and no new toolchain is assumed available. [R10]

Exemplar-based synthesis can transfer natural form and sketch-controlled feature style, potentially improving difficult fine geometry. It risks repeating recognizable source patterns, inappropriate scaling, seams and broken drainage/material consistency. Earth data rights and source roles remain binding. It is a possible constrained detail method after a demonstrated need, not a substitute for required geography. The exemplar paper itself separates appearance from geological correctness. [R12]

Multi-scale erosion amplification is a particularly relevant speed/fidelity alternative. Schott and colleagues provide a method and released implementation for adding terrain structure through erosion, thermal and deposition stages across scales. The code documents Windows/Linux compilation and OpenGL 4.3 compute shaders. A bounded trial could be justified if the CPU coupling adds cost without improving the three families. Current GPU authority is separate, and fixed stages, finite basins and region boundaries still need proof. Availability of code does not establish those properties or a full-LP runtime. [R20]

Houdini or comparable established terrain tools offer interactive layered authoring and erosion controls. They might shorten particular construction tasks. Licensing, automation, nondestructive control preservation, open-format export and reproducibility would need an actual local proof. Their default water/debris options can change the meaning of the exported height surface, so apparent polish cannot be accepted without data readback. No purchase or installation is proposed. [R13]

A new custom engine or learned generator has no demonstrated integration advantage in the evidence reviewed here. Either needs a specific unmet requirement, an available implementation/data basis and a bounded proof before selection. Repeated local failure is not enough to choose either automatically. The response is a diagnosis and a concrete alternative, not an unsupported ranking of tools.
""")

page('Decision process schedule and scope controls',"""
Review decision A is the construction objective: accept the proposed hybrid of authored/regional construction, preserved F3 procedures and applicable physical refinement, or require a different level of simulated geological history. I recommend the hybrid because it directly preserves a demonstrated quality success and limits work not needed for the first usable terrain product. This is a project inference from the evidence, not a theorem about optimal terrain generation.

Review decision B is the first implementation increment: permit the narrow public-component adapter proof and the specification of a defensible wall/cap recipe. Use the existing installed environment and retained tests. One initial execution stays within the stated 600-second/four-CPU/4-GiB ceiling. No new engine, broad reference procurement, GPU rollout or large regional run is included in this decision.

For each increment, name the product improvement, existing work to reuse, exact inputs, expected output, resource bound and stopping condition. The first proof is successful only if it resolves the named coupling questions without losing the rulings. An exit code alone does not satisfy that condition.

After the proof, present the concrete three-family run footprint and cost derived from measurements. Request approval where the standing resource/model-use gates require it. A small useful continuation within an approved scope can proceed; repeating a successful check or opening an unrelated source ledger needs a reason tied to the next terrain decision.

Two failed fixes trigger diagnosis and an author check before further variants or expansion. That stop protects time and funds; it does not declare an inferior export acceptable or abandon the fidelity requirement. Present the failing witness, mechanism implicated, bounded alternatives and expected benefit of the next step.

The full-build schedule cannot yet be stated responsibly. It depends on class recipe success, routing/basin compatibility, measured per-region work, outside context and the amount of actual correction. Report those uncertainties openly. Once class and contact measurements exist, forecast the remaining work from the current domain denominator and observed cost, with a range and its assumptions.

The author's definitions can support faster review if display scale, surface band, location and comparison purpose are explicit. Broad terms such as naturalness should be anchored to the retained F3 example and applicable real terrain, without replacing them with invented numerical thresholds. Separate fixed world rulings from provisional diagnostic choices so that obsolete pilot controls do not consume the next production cycle.
""")

page('Delivery preservation and transfer beyond LP',"""
The full LP release should contain native terrain/bed/water tiles, appropriate marine products, ownership and control manifests, drainage exchanges and the restart state needed to reproduce accepted work. Keep the accepted class recipes, exact source identities, selected forcing/material assumptions and review decisions together. Reuse the current production store, checkpoint journal and safe I/O.

The author needs a usable GIS view, not a forensic exercise. Provide a labelled LP overview, native terrain-family/contact views, a legend, vertical units, meaningful NoData and the exact question attached to any pending review. The source data and display effects remain distinguishable. Do not mistake shader detail or vertical exaggeration for improved elevation geometry.

A changed regional height, water connection or shoreline invalidates relevant downstream layers. Track that dependency through terrain, water/drainage and affected climate outputs. The staged plan does not require a new atmosphere simulation in every erosion step; it requires honest forcing assumptions now and correct recomputation when derived fields are released.

Preserve approved output and its generating code before expansion. A new accepted child has its own identified decision and data identity. Historical ancestor approval, a qualified bank or a software pass cannot confer that state automatically. Retired LV87/QR91/CD106/AD107/TF111 surfaces remain historical evidence and do not become new seeds under another filename.

Keep current unique inputs and meaningful failure witnesses. Large noncritical history already has verified cold custody and restoration metadata. Further removal requires the author's applicable authority. Do not resume the completed retention audit merely because a future run needs one archived witness; restore that witness and proceed.

LP is the first full benchmark because it combines mountains, plains, raised terrain, basins, lake/river systems, fjords, islands and coast-to-basin contacts. Its success demonstrates a reusable execution and review method across that mixture. It does not establish every world class. Classes absent from LP receive a focused mechanism/reference check when their first mapped region requires them.

Before moving to another continent, demonstrate one controlled LP edit that reproduces the affected terrain and contact products, with the necessary water/climate dependencies correctly updated or explicitly awaiting their own work. This tests maintainability as part of delivery rather than treating the completed raster as an unreproducible endpoint.
""")

LOCAL=[
('P01','Complete F3 construction and scope','ChatGPT/world_model/approved_constructions/lp_f3_v5.json',
 'Fifteen preserved source entries, recorded inputs and the exact accepted candidate. At cleanup completion, source/output identities matched. The catalog expressly limits ancestor/descendant acceptance and records procedural construction.'),
('P02','Current lake and high-plain controls','ChatGPT/world_model/profiles/lp_d109_water_and_high_plains_v1.json',
 'Individual lake stages/depth ownership, the 35 m shore-ring relation and separate 4800 m high-plain reference. Current author rulings and later amendments govern.'),
('P03','Experimental material and water interfaces','ChatGPT/world_model/terrain_history.py; terrain_basins.py; terrain_lateral.py',
 'Source inspection confirms separate finite-water and routing/discharge updates. Those modules remain development components, with applicable regression tests and known limitations.'),
('P04','Legacy LP inventory','ChatGPT/world_model/profiles/lp_production_manifest_v1.json',
 '105 historical instances and 12 legacy class names. The document retains a 25 m planning value and states that superseding overlays/subclasses are required; it is not current production authority.'),
('P05','Historical native component tests','ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_LOG_native-focused-tests_v1.txt',
 'Records 23 focused tests. This document reads the retained result; it does not claim a fresh rerun or whole-model morphology validation.'),
('P06','Cleanup and later affected test evidence','ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_LOG_cleanup-result_v1.json',
 'Completed approved archive manifest; preserved F3 identities; separate 23-test working-tree result, with scope limitations. Custody and software evidence remain distinct from terrain acceptance.'),
('P07','Production objective and subsequent corrections','ChatGPT/world_model/LP_DISTRICT_CARVER_ARCHITECTURE_2026-11-20.md',
 'Superseding notes identify the later route, preservation and reference-policy changes. The historical body must not be reused as current lake/height authority.'),
('P08','Installed component evidence','F:/LP-terrain/ChatGPT/world_model/evidence/ph115/dependencies_r1/out/environment/Lib/site-packages/landlab',
 'Landlab 2.11.0 distribution and relevant component directories remain. Both SPACE variants have the receiver-size rejection in local source. No new numerical execution or install was performed.'),
('P09','Active component dispositions','ChatGPT/world_model/terrain_components.json',
 'Links retained construction, controls, infrastructure, experimental helpers and retired outputs to their continuation roles. It is a disposition catalog, not a runnable completed scientific coupling.'),
('P10','Prior annotated terrain bibliography','ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_REF_terrain-literature_v1.md',
 'Consulted with the linked process and graphics annotations. Prior full-reading/access claims remain attributed to those records. This document performs targeted source checks and makes no exhaustive new-literature or numerical-reproduction claim.'),
]
page('Project evidence and document boundaries',"""
Project evidence identifiers point to the retained records below. Relative paths are beneath C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/.claude/worktrees/obligations-registry unless another drive is specified. Large archived historical payloads may require restoration to reproduce their original path.

The review basis is the retained source and audit evidence through local commit 133e0ecb3, plus the cited primary-method and official-software checks for this document. Pre-existing unrelated dispatcher/build-plan/storage edits remain in the working tree and are not silently included as an approved new architecture.
""",[
('localrefs',LOCAL[:5]),
('p','Local records are the authority for what this project actually built, tested, accepted or retained. External publications establish a method or its limitations; they cannot fill a missing local execution result.')
])
page('Project evidence continuation',extra=[
('localrefs',LOCAL[5:]),
('p','Research scope: selected primary papers, method/limitations sections, official component interfaces and the existing annotated bibliography were consulted. The 2019 review was recovered from its verified cold archive by exact SHA-256; selected passages and prior access notes were reused. A web fetch size failure did not cause reacquisition of the retained paper.'),
('p','This report does not claim to have read every linked subsource, reproduced paper benchmarks, tested alternative engines, evaluated a commercial licence or validated world-specific parameters. Source-specific limits appear in the following annotated references. No unresolved access or implementation gap is relabelled as completed.'),
('p','The new architecture is proposed. Preparation of this document does not release a scientific coupling, real terrain attempt, revised ruling, GPU run or publication hold. The two review decisions in the preceding implementation section are the intended next authority point.')
])

for group,title in [(SOURCES[:5],'References for construction and river evolution'),
                    (SOURCES[5:10],'References for slope and basin behavior'),
                    (SOURCES[10:15],'References for alternatives and engineering'),
                    (SOURCES[15:],'References for delivery and layered erosion')]:
    page(title,extra=[('refs',group)])

PAGES.insert(9,('Implementation interfaces and data ownership',blocks("""
The proposed new code boundary is one terrain-process adapter and declarative family recipes. These are proposed additions, not existing completed modules. Keep the existing dispatcher, binding/control readers, production store and checkpoint journal. A profile selects an explicit experimental route; the generic binding route's current refusal of unqualified height carving is not bypassed.

The adapter receives the regional surface and context, registered metric frame, material/cover state, water/solid stocks, protected masks, boundary exchanges and selected recipe. It creates the documented component fields, executes only the selected process steps, reconciles their changes and returns the same owned state. Existing source/input identities and the new component/recipe identities enter the restart signature.

Field meanings must be fixed before conversion. Bedrock elevation and surface elevation are metres in the world datum. Cover is a thickness; bulk cover volume is not automatically solid volume when porosity or density changes. Pending sediment uses a declared solid-volume basis, water storage uses water volume, and discharge is a volume rate. Conversions belong at the adapter boundary and are exercised independently.

Time requires the same care. The retained native code labels rates per year, while mechanical material parameters may use SI seconds. State whether an evolution year is an Earth unit or a world unit, convert forcing and coefficients consistently, and take world gravity from the current contract. Do not adopt 9.81 m/s², unit rainfall or published example rates as world facts.

Assign one writer to every change. Public incision/transport updates the owned channel rock and cover. The soil operator moves or produces the applicable cover. The lake interface owns storage and outlet exchanges. The retained NativeLandscape.evolve whole update must not also run over fields already updated by public components in the same episode. Its state, restart and useful helpers can be reused without duplicating its evolution path.

Outputs include the evolved surface/bed/cover, water stage/storage, drainage and exchange records, changes to material stocks, fixed-control readback, component/recipe identities, and restart. Fail explicitly on unknown masks, incompatible units, missing required fields or unexplained balance residuals. Do not replace an exception with a plausible-looking array.

Family configuration distinguishes structure, materials, process selection, forcing episodes and protected geometry. A coefficient is not automatically an author ruling. An accepted recipe records its demonstrated role and limits. Internal configuration changes normally need a new source/configuration identity; they do not justify a new registry row or a general obligation-repair campaign.
""")))
PAGES.insert(10,('First proof cases and exit conditions',blocks("""
Use small manufactured domains and independently known inputs to answer the named interface questions. The following cases are the proposed first proof, reusing existing fixtures where possible. The execution ceiling covers the whole first owned job, not a separate allowance for every case.

Case one is a receiving channel with known water and sediment supply. Check that rock lowering, alluvial change, exported sediment and retained stock reconcile under the selected law. Use an analytical or independently calculated expectation for a simple setting. Preserve the existing regression against simultaneous deepening using stale bed heights.

Case two is finite depression storage. Supply less water than the known spill capacity, then enough to exceed it. Water must remain or overflow in the expected amount while the ground remains unchanged by the storage calculation. Include a prescribed two-outlet exchange with a known test split; its branch transfers must sum to the available supply and reconverge without duplication. That fixture does not calibrate the real lakes' hydraulic partition.

Case three places a protected internal lake/shore feature and a signed inlet/outlet exchange within a changing surrounding surface. Exercise the selected component's actual internal-node treatment. Verify the registered stage/bed and geometry controls in their stored representation, then reconcile any explicitly imposed boundary exchange. Matching edge-only controls is insufficient.

Case four exposes a material contact in a small rock/cover patch. Check the contact's physical position, transfer of material and absence of invented cover or negative stocks as the selected mechanism acts. A zero-duration or disabled path must preserve its relevant input. The response must follow the declared material role; this is a mechanism check rather than a finished-wall demonstration.

Across these cases, interrupt and resume once through the existing journal, independently inspect saved fields, and compare an appropriate smaller timestep where episode splitting can affect results. Numerical tolerances follow the stored precision and existing contract or an independently justified error bound. Do not enlarge a tolerance after observing a failure simply to obtain a pass.

The proof exits successfully only when required fields/units, water and solid transfers, protected controls, receiver changes and restart behave as specified. It cannot award F3 appearance, validate a whole class or support a full-LP ETA. A failure identifies the exact assumption or interface to correct. If the public route cannot represent a required condition within a bounded repair, present the concrete alternative instead of growing an unsupported solver.

The next artifact after a successful proof is the actual three-family terrain comparison. No new standalone diagnostic target or bank-qualification campaign is inserted as a substitute. The first wall/cap recipe must be explicit before that build, including what the chosen model does not represent.
""")))
PAGES[0][1].append(('note','Reading guide: architecture pages 4–7; terrain families 8–9; implementation 10–12; LP benchmark and resources 13–14; assessment and decisions 15–18; delivery and project evidence 19–21; annotated sources 22–25.'))


def hyperlink(para,label,url):
    h=OxmlElement('w:hyperlink')
    h.set(qn('r:id'),para.part.relate_to(url,RT.HYPERLINK,is_external=True))
    run=OxmlElement('w:r');props=OxmlElement('w:rPr')
    color=OxmlElement('w:color');color.set(qn('w:val'),'174B75');props.append(color)
    run.append(props);text=OxmlElement('w:t');text.text=label;run.append(text);h.append(run);para._p.append(h)


def inline(para,text):
    source_map={s[0]:s[4] for s in SOURCES}
    for piece in re.split(r'(\[R\d\d\])',text):
        if re.fullmatch(r'\[R\d\d\]',piece) and piece[1:-1] in source_map:
            hyperlink(para,piece,source_map[piece[1:-1]])
        else:para.add_run(piece)


def diagram(path):
    import math
    from PIL import Image,ImageDraw,ImageFont
    image=Image.new('RGB',(2000,900),'white');draw=ImageDraw.Draw(image)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',42)
    small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',29)
    def box(x,y,label):
        draw.rounded_rectangle((x,y,x+560,y+200),radius=12,fill='#F2F4F5',outline='#344B57',width=3)
        draw.multiline_text((x+280,y+100),label,font=font,fill='black',anchor='mm',align='center',spacing=8)
    box(50,60,'Authored controls\nRegional structure')
    box(720,60,'Shared rock soil\nWater sediment state')
    box(1390,60,'Family construction\nProcess steps')
    box(1390,490,'Renew drainage\nMaterial transfers')
    box(720,490,'Compose districts\nVerify and save')
    box(50,490,'Three family review\nFull LP benchmark')
    def arrow(points):
        draw.line(points,fill='#344B57',width=4)
        a,b=points[-2:];angle=math.atan2(b[1]-a[1],b[0]-a[0])
        draw.polygon([b,(b[0]-20*math.cos(angle-.45),b[1]-20*math.sin(angle-.45)),
                         (b[0]-20*math.cos(angle+.45),b[1]-20*math.sin(angle+.45))],fill='#344B57')
    arrow([(620,160),(710,160)]);arrow([(1290,160),(1380,160)])
    arrow([(1670,270),(1670,480)]);arrow([(1000,270),(1000,480)])
    arrow([(710,590),(620,590)])
    arrow([(1380,590),(1335,590),(1335,330),(1210,270)])
    draw.multiline_text((1300,380),'Repeat',font=small,fill='black',anchor='rm')
    draw.text((1000,805),'F3 preserved     Explicit world controls     Acceptance of actual terrain',font=small,fill='black',anchor='mm')
    image.save(path,dpi=(300,300))


def make_document(out):
    out.mkdir(parents=True,exist_ok=True);diagram(out/'architecture.png')
    doc=Document();section=doc.sections[0]
    section.page_width=Inches(8.5);section.page_height=Inches(11)
    section.left_margin=section.right_margin=Inches(.75)
    section.top_margin=Inches(.65);section.bottom_margin=Inches(.65)
    section.header_distance=section.footer_distance=Inches(.3)
    normal=doc.styles['Normal'];normal.font.name='Arial';normal.font.size=Pt(11)
    normal.paragraph_format.line_spacing=1.03;normal.paragraph_format.space_after=Pt(7)
    for name,size in [('Title',22),('Heading 1',16),('Heading 2',11)]:
        s=doc.styles[name];s.font.name='Arial';s.font.size=Pt(size);s.font.color.rgb=RGBColor(0,0,0)
        s.paragraph_format.keep_with_next=True
        s.paragraph_format.space_before=Pt(8 if name=='Heading 2' else 0)
        s.paragraph_format.space_after=Pt(7)
    footer=section.footer.paragraphs[0];footer.alignment=2
    footer.add_run('LP terrain architecture   1 December 2026   ').font.size=Pt(9)
    f=OxmlElement('w:fldSimple');f.set(qn('w:instr'),'PAGE');footer._p.append(f)
    for i,(title,items) in enumerate(PAGES):
        if i:doc.add_page_break()
        if i==0:
            doc.add_paragraph('LP terrain architecture and delivery plan','Title')
            sub=doc.add_paragraph('Evidence justification alternatives and the first full LP benchmark')
            sub.runs[0].font.size=Pt(11);sub.paragraph_format.space_after=Pt(10)
        doc.add_paragraph(f'{i+1} {title}','Heading 1')
        for kind,value in items:
            if kind in ('p','note'):
                p=doc.add_paragraph();inline(p,value)
                if kind=='note':
                    for r in p.runs:r.font.size=Pt(9)
            elif kind=='figure':
                doc.add_picture(str(out/value),width=Inches(6.9))
            elif kind=='table':
                headers,rows=value
                table=doc.add_table(rows=1,cols=len(headers));table.autofit=False
                widths=[1.4,2.65,2.95] if len(headers)==3 else [2.0,5.0]
                for j,width in enumerate(widths):table.columns[j].width=Inches(width)
                trPr=table.rows[0]._tr.get_or_add_trPr();repeat=OxmlElement('w:tblHeader');trPr.append(repeat)
                for j,label in enumerate(headers):
                    c=table.rows[0].cells[j];c.text=label
                    sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'E9EDF0');c._tc.get_or_add_tcPr().append(sh)
                    for r in c.paragraphs[0].runs:r.bold=True
                for row in rows:
                    cells=table.add_row().cells
                    for j,text in enumerate(row):cells[j].text=text
                for row in table.rows:
                    cant=OxmlElement('w:cantSplit');row._tr.get_or_add_trPr().append(cant)
                    for j,c in enumerate(row.cells):
                        c.width=Inches(widths[j])
                        for p in c.paragraphs:
                            p.paragraph_format.space_after=Pt(4);p.paragraph_format.line_spacing=1.0
                            for r in p.runs:r.font.name='Arial';r.font.size=Pt(9.5)
                doc.add_paragraph().paragraph_format.space_after=Pt(0)
            elif kind=='refs':
                for ident,author,ref_title,venue,url,annotation in value:
                    p=doc.add_paragraph(f'{ident}  {author}','Heading 2')
                    p=doc.add_paragraph();hyperlink(p,ref_title,url);p.add_run('. '+venue)
                    inline(doc.add_paragraph(),annotation)
            elif kind=='localrefs':
                for ident,label,path,note in value:
                    doc.add_paragraph(f'{ident}  {label}','Heading 2')
                    p=doc.add_paragraph(path)
                    for r in p.runs:r.font.size=Pt(9)
                    inline(doc.add_paragraph(),note)
    doc.core_properties.title='LP terrain architecture and delivery plan'
    doc.core_properties.subject='Proposal with evidence limitations alternatives and author review decisions'
    doc.core_properties.author='Codex for the project author'
    doc.save(out/'architecture_full.docx')
    plain=[]
    for i,(title,items) in enumerate(PAGES):
        plain += [f'{i+1} {title}','']
        for kind,value in items:
            if kind in ('p','note'):plain += [value,'']
            elif kind=='table':
                headers,rows=value
                plain += ['; '.join(headers),'']+[' '.join(h+': '+v+'.' for h,v in zip(headers,row)) for row in rows]+['']
            elif kind in ('refs','localrefs'):
                for entry in value:plain += ['\n'.join(entry),'']
    (out/(STEM+'.txt')).write_text('\n'.join(plain),encoding='utf-8',newline='\n')
    summary=dict(title=doc.core_properties.title,sections=len(PAGES),references=len(SOURCES),
                 words=len(' '.join(plain).split()),new_terrain_runs=0,architecture_state='PROPOSED_FOR_AUTHOR_REVIEW',
                 sources=[dict(id=s[0],author=s[1],title=s[2],url=s[4]) for s in SOURCES])
    (out/'DOCUMENT.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in summary.items() if k!='sources'}))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,required=True)
    make_document(parser.parse_args().out)
