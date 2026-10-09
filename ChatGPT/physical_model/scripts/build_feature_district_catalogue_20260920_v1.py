"""Build a manually reviewed reference taxonomy; this is not a terrain classifier.

The curated records distinguish visible morphology from inferred processes.
Outputs are documentation and a reusable JSON catalogue, never production masks.
"""
import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'ChatGPT/physical_model/outputs/reference_classification_20260920_01'
DOC = ROOT/'ChatGPT/CEAROI_FEATURE_AND_DISTRICT_REFERENCE_CATALOGUE_2026-09-20.md'
INVENTORY = OUT/'reference_inventory_v2.json'

# id | subject | kind | useful observation | caution | candidate districts
REFERENCE_NOTES = r'''
001|Africa overview with adjacent oceans|stylized relief|Plateau interiors, isolated uplands, rift/lake belt, broad basins and continental-margin contrast|Stock illustration; colour and dramatic relief are not measurements|D05,D07,D08,D10,D29
002|Central/eastern Africa drainage relief|regional relief|Dense branching basin drainage beside a much rougher eastern highland/lake belt|White river strokes are cartographic lines; do not carve their display width|D05,D07,D10
003|Reno raised-relief map|photographed physical map|Elongated ranges, quieter intervening basins, mountain fronts and a large lake|Perspective, lighting and physical-model exaggeration obscure actual gradients|D06,D11,D12
004|Alps and Po foreland|regional relief|Interlocking crests and tributaries contrast with a broad quiet foreland; curved range continuity|Rendered shading amplifies slopes; alpine appearance alone does not prove every valley is glacial|D01,D11,D12
005|Monterey Bay canyons|bathymetric map|Shelf-connected canyon heads, tributary junctions, a main trunk and intercanyon divides|Small map supports network form better than cross-section dimensions|D23,D24,D25
006|Southwest Indian/Southern Ocean|bathymetric map|Segmented ridges, fracture trends, plateaus/rises, isolated highs and broad basins|Annotation lines are not relief; spreading rate and crustal age need independent evidence|D26,D27,D29,D30
007|Arctic ocean floor|bathymetric map|Large shelves and deep basins separated by coherent ridges in polar geometry|Polar view is not a rectangular distance grid; glacial history is not implied everywhere|D23,D29,D31
008|Global topography and bathymetry|global relief|Continuity of ocean ridges, continents, deep basins and major mountain belts|Small overview cannot supply local roughness amplitudes; ETOPO attribution is visible but no DEM was extracted|D03,D09,D26,D27
009|Norwegian Sea depth and currents|scientific schematic|Coastal and shelf-edge routes, offshore branches, basin recirculation and plateau edges shown together|Arrows are an interpreted flow overlay; do not transfer their directions to Cearoi|D23,D29,D31,D32
010|Gulf of Mexico/Florida/Bahamas/Cuba|bathymetric relief|Broad banks, steep margins, a quiet deep floor and localized rough slope provinces|Salt deformation and carbonate construction are contextual interpretations, not derivable from colour|D23,D24,D25,D26,D34,D36
011|Alabama-named terrain illustration|stylized relief|Feathered plateau margins, connected branching incision and quiet upland remnants|Filename is not geographic proof; use illustrated morphology rather than literal Alabama placement|D08,D10
012|Oblique Europe illustration|stylized relief|Continental mosaic, narrow mountain belts, peninsulas, islands and marginal seas|Perspective and apparently generalized terrain make fine structure and positions unreliable|D01,D09,D16,D23
013|Europe illustrated physical map|stylized relief|Broad lowlands, curved southern mountain belts, peninsulas and separated basins|Illustrative geography and colours need corroboration from the more detailed Europe map|D01,D02,D09,D12,D16
014|Unidentified island/relief illustration|stylized relief|Ridge spines, fluted slopes, saddles, narrow water passages and offshore shoulders|Terraced-looking contour bands and repeated peak shapes may be drawing artifacts|D01,D16,D19
015|Detailed Europe physical map|labelled physical map|Alpine arcs, Iberian plateaus, eastern plains, Scandinavian mountain/lake contrast, Mediterranean islands and Iceland|Labels and tint complicate texture analysis; Iceland is a small regional view rather than a dedicated detail map|D01,D04,D08,D09,D12,D14,D15,D16,D20,D23
016|Georgia relief|regional relief|Ridge-and-valley terrain grades into dissected uplands and a gently veined coastal plain|Tinted lowlands are not evidence of absent drainage or a particular soil/biome|D04,D05,D09,D11,D17
017|Greenland bed beneath ice, oblique|bed relief|Rugged marginal bed surrounds a broad lower interior; bed routes continue toward the coast|Removing the ice in a visualization is not an equilibrated future ice-free coastline|D22,D15
018|Greenland ice-surface contour map|ice-surface map|A smooth broad ice dome contrasts with exposed jagged margins and coastal inlets|Ice-surface contours must not replace bed topography|D21,D15
019|Greenland bed and ice-thickness panels|scientific map|Panel a is bed elevation; panel b is ice thickness; their patterns are clearly different|Despite ambiguous filename wording, panel b is not surface elevation or bed elevation|D21,D22,D15
020|Himalayas oblique illustration|stylized relief|A major arcuate mountain front, higher hinterland and a broad lowland foreground|Strong artistic exaggeration; use the India relief map to corroborate broad structure|D02,D08,D10
021|India/Himalaya/Tibetan region relief|regional relief|Collision front, dissected high hinterland, quiet foreland, peninsular plateau and coastal escarpments|Render supports relative relief and adjacency, not direct height calibration|D02,D08,D10,D11,D16
022|Hawaiian islands and submarine flanks|bathymetric relief|Complete island edifices, offshore highs, asymmetric flanks and labelled slide/slump/debris forms|Survey blocks, tracks and watermarks are not geomorphology; Titha layout stays reserved|D19,D24,D25,D30
023|Kansas relief|regional relief|Low-relief plains still contain drainage veining, broad divides and district-scale contrast|Colour span does not mean Alpine relief; retain quiet controls|D09,D10
024|Global ocean-floor overview|global relief|Long spreading systems and basin-scale contrasts remain visible without close detail|Local channels, bedforms and exact depths unresolved|D26,D27,D29
025|North Atlantic globe relief|regional ocean relief|Basin-wide ridge/fracture fabric, continental shelves, margins and northern connecting highs|Globe perspective distorts lengths; relief exaggeration/source artifacts need filtering|D23,D26,D27,D29,D31
026|Minnesota relief|regional relief|Large and small lakes, comparatively gentle surfaces, regional uplands and incised river corridors|Lake fields do not identify each hollow as a kettle; ice history remains a separate inference|D13,D14,D10
027|Unidentified coastal peninsula|stylized relief|A curved coastal range, headlands, an embayment, offshore islands and asymmetric lowland widths|No reliable place label; do not identify it as Florida or copy its literal geometry|D16,D18,D23
028|Madagascar elevation map|labelled physical map|Long off-centre highlands, a narrower eastern coastal strip and broader western lowlands|Green is an elevation class here, not automatically rainforest; fine lavaka gullies are not resolved|D18,D05,D08,D09
029|Wisconsin relief|regional relief|Strong contrast between deeply dissected southwestern country, gentler lake country and Great Lakes margins|Specific glacial landforms need independent geology; state boundaries are not district boundaries|D05,D13,D14,D17
030|Africa labelled physical overview|labelled physical map|Continental river/lake networks, elevated regions, isolated massifs and coastal lowlands|Small scale supports province adjacency, not detailed surface texture|D05,D07,D08,D10
031|Oregon relief|regional relief|Coastal mountains, a quieter longitudinal valley, volcanic peaks, plateaus and dissected interior basins|Do not give the whole state one mountainous or arid recipe|D01,D06,D08,D12,D19,D16
032|Pennsylvania relief|regional relief|Long curved parallel ridges, longitudinal valleys, selective cross-ridge gaps and dissected plateau country|A direction field is needed; generic dendritic noise cannot reproduce trellis organization|D04,D05,D08
033|Labelled oblique shore bathymetry|bathymetric illustration|Seamount-like highs, a channel, linear ridge and labelled ripple field|Features have different mechanisms and scales; tiny ripples cannot be enlarged into kilometre waves|D23,D24,D30,D33
034|South America relief with rivers|continental relief|Long western cordillera, plateau segments, huge branching lowland basins, eastern uplands and dissected southern coasts|Vegetation colour and snow tint do not quantify relief or establish Cearoi climate|D03,D05,D08,D10,D15,D17
035|Northern Africa printed physical map|labelled physical map|Atlas belt, Saharan massifs/plateaus, basin lowlands, Nile corridor and eastern rift/highland structure|Map can support broad desert-region relief but not dune spacing, rock type or current erosion rate|D03,D05,D07,D08,D10
036|Texas relief|regional relief|Western mountains, plateau/scarp transitions, veined interior plains and coastal lowlands|Aridity-dependent textures remain a later climate-stage choice in Cearoi|D06,D08,D09,D11,D17
037|NE Atlantic and North Sea relief|bathymetric relief|Broad shallow shelf with deeper routes, a pronounced shelf edge and adjacent oceanic relief|Small labelled sites/abbreviations lack their source caption; do not invent their meaning|D23,D29,D31,D32
038|Unidentified ridge/valley illustration|stylized relief|Long aligned ridges, fluted sides, longitudinal troughs and cross-cutting gaps|Text and geometries are illustrative; use Pennsylvania as the stronger structural analogue|D04,D01
039|Greenland surface topography and surrounding bathymetry|scientific map|Smooth ice-covered interior, rugged fjord margins, shelf routes and adjacent deep ocean|Mixed surface/bed domains require an explicit mask; coloured profiles/boxes are annotations|D21,D15,D23,D31
040|Washington relief|regional relief|Alpine ranges, volcanic edifices, dissected plateau edges, broad quiet interiors and a complex coastal sound|Relict channels are visible candidates, but their flood history is not encoded by relief alone|D01,D08,D09,D13,D16,D19
041|United States national relief|continental relief|Cordilleras, basin/range terrain, interior plains, Appalachians, Great Lakes and coastal plains form one mosaic|Alaska/Hawaii are displaced insets, not neighbouring model tiles; watermarks are not relief|D01,D03,D04,D06,D08,D09,D10,D13,D17,D19
'''

# id | name | domain | signature | controls | refs | evidence | stage gate | check
LAND_FEATURES = r'''
L01|Branching mountain crests and spurs|land|Connected sharp crests separating nested valleys; secondary spurs diverge from main spines|Uplift structure, relief envelope, incision, rock resistance|004,021,031,040|direct|L3 within approved envelopes|Crests remain connected while tributary density changes; no beads of isolated peaks
L02|Broad rounded uplands|land|Wide convex divides and dissected hills without a sharp alpine skyline|Structure, material, weathering and denudation history|016,028,029,034|direct|L3 shape; climate-specific weathering later|Low local relief remains distinct from low absolute elevation
L03|Folded parallel ridge belts|land|Long curved ridges and intervening longitudinal valleys|Structural orientation and alternating resistance|015,032,038|direct|L2 structure then L3|Ridges curve together; valleys and crossings agree with the structural field
L04|Asymmetric structural ridges and cuestas|land|A steeper scarp face opposite a gentler dip-like slope|Layer attitude and resistance; profile confirmation needed|032,035,038|interpreted|L3 only with structure support|Profiles show directional asymmetry rather than identical sine-wave ridges
L05|Fault-front scarps and tilted blocks|land|Elongated steep fronts beside relatively low basin floors|Fault geometry, relative displacement, degradation|003,031,041|interpreted|Reconciled L2 plus L3|Front continuity, basin placement and drainage crossings stay compatible
L06|Plateau/tableland interiors|land|Elevated comparatively quiet interiors, sometimes divided into remnants|Broad uplift, substrate and later incision|011,021,031,036|direct|L3|Preserve quiet elevated ground rather than filling it with mountain texture
L07|Dissected escarpments and feathered edges|land|Branching notches cut a steep edge and leave projecting remnants|Edge geometry, outlets and local incision|011,031,036,040|direct|L3|Dissection connects to downstream routes without erasing the plateau
L08|Isolated massifs and residual uplands|land|Large local highland groups separated by broad lower country|Inherited structure and differential erosion; origin not inferred from silhouette|001,030,035|direct|Authored membership and L3|Keep isolation and approach terrain; do not join all highs into one range
L09|Steep volcanic cones|land|Dominant edifice with broadly radial but irregular flank drainage|Approved volcanic setting, construction and erosion|031,040|interpreted|L2 authorization then L3|Retain edifice identity with irregular radial valleys and no perfect spoke wheel
L10|Broad shield-like volcanic edifices|land_coast|Wide flanks and multiple structural shoulders continuing offshore where relevant|Volcanic history, substrate and flank stability|022|interpreted|Approved volcanic setting; Titha detail reserved|Whole edifice is continuous across the shoreline; no generic narrow cone substitution
L11|Rift corridors and fissure-aligned relief|land|Elongated depressions or aligned constructional relief within a wider upland|Extension, faults and volcanism where independently supported|001,002,015,030|contextual|L2 controls required|Extension is not replaced with collision texture; fissures are not compulsory everywhere
L12|Lava surfaces and constructional benches|land|Younger constructional surfaces interrupt an older erosional pattern|Volcanic chronology and material; detailed forms weakly represented here|015,022|contextual|Optional later detail with approved volcanic history|Keep event order and avoid confusing a shading band with a lava front
L13|Dendritic valley networks|land|Nested branching tributaries converge on coherent trunk valleys|Drainage graph, gradient, material and climate-dependent density|002,004,011,016,023,034|direct|L3 neutral form; climate refinement later|Paths connect through districts and legal water ports; no arbitrary dead ends
L14|Trellis valleys and water gaps|land|Longitudinal valleys with selected cross-ridge drainage connections|Folded/tilted structure, drainage history and approved gaps|015,032,038|direct|L2/L3|Crossings are selective and connected; do not cut every ridge at regular intervals
L15|Bedrock gorges and narrow passes|land|Confined deep routes through otherwise continuous high ground|River/ice incision, structure and author pass constraints|004,021,031,040|direct|L3 protection and routing contracts|Pass floors connect to both approaches without opening unauthorized gaps
L16|Broad valley and intermontane floors|land|Quiet elongated floors bounded by more dissected slopes|Basin geometry, sediment and receiving level|003,004,015,031|direct|L3; sediment/hydrology refinement L8|Floors follow valid gradients and widen naturally at confluences
L17|Mountain-front fans and aprons|land|Depositional wedges spreading from confined outlets onto lower ground|Sediment supply, slope break, accommodation and event history|003,021,036|interpreted|L3 shape candidate; sediment budget L8|Source outlet and fan agree; aprons do not become uniform collars
L18|Quiet but veined plains|land|Broad low-relief surfaces with subtle drainage and varied divides|Base gradient, substrate and drainage density|016,023,036,041|direct|L3|Retain low amplitude while maintaining connected visible drainage
L19|Floodplains and meander belts|land_water|Broad river corridors, bends and locally multiple channels|Discharge, sediment, gradient and flood regime|002,023,034,041|interpreted|L3 corridors; quantitative L8|Channel and floodplain widths are distinct; depicted river strokes are not bankfull widths
L20|Delta and distributary-mouth complexes|coast_lake|A river-fed depositional mouth with branching routes and lobes|Sediment delivery, receiving water, tides/waves and history|034,035,041|contextual|L8/L4/L9; no new coastal land without authority|Do not impose a delta on every river mouth or close a protected sea passage
L21|Estuaries and drowned river mouths|coast|Embayed lower river reaches connected to marine water|Relative sea level, valley geometry, tidal exchange and sediment|015,027,034,041|interpreted|Marine identity first; L4/L8/L9 refinement|Differentiate estuary, freshwater lake and fjord instead of using one blue mask
L22|Elongated rift/lake basins|lake_land|Long basins organized within highland or fault corridors|Extension, basin thresholds and lake water balance|001,002,030,035|interpreted|L2/L3 lake surface; L8 bed|Keep lake level, bed and outlet threshold separate
L23|Closed interior basins|land_lake|A real low region surrounded by higher divides, with or without standing water|Structure, inherited topography and later water balance|003,021,031|interpreted|L3 depression identity; L8 water balance|Do not automatically fill every depression or label it a desert playa
L24|Lake-rich low-relief/hummock terrain|land_lake|Many distinct water bodies, irregular divides and local relief contrasts|Inherited bed, glacial/depositional history where supported|015,026,029|direct|L3 identities; origin and fine detail conditional|Preserve individual body IDs; not every hollow is a lake or a kettle
L25|Large-lake shelves, embayments and connecting necks|lake_coast|Articulated shore, peninsulas, bays and narrow links around large freshwater bodies|Author water identities, basin geometry and levels|026,029,041|direct|L3 surfaces; beds L8|No lake-to-sea leaks; narrow freshwater connections survive downsampling
L26|Fjords and drowned glacial troughs|coast|Long branching steep-sided marine inlets connected to inland troughs|Ice history, bed sills, relative sea level and marine exchange|015,018,034,039|interpreted|Authored coast plus cold proxy; detailed history conditional|Marine inlet stays open; submerged sill does not become a dam or land bridge
L27|Rocky headlands and embayments|coast|Alternating promontories, bays and offshore rocks linked to inland structure|Rock resistance, structure, sea level and coastal erosion|014,015,027,040|direct|L3 authored coast; storm detail later|Sub-map elaboration preserves authored coast and landmass identity
L28|Coastal cliffs and benches|coast|Localized steep coastal drops with occasional lower shelves|Material strength, structure, erosion and relative sea level|027,028,039|interpreted|Existing cliff rulings; new material rates unresolved|Use localized cliffs instead of a continuous seawall or uniform coastal step
L29|Islands, archipelagos and strait throats|coast_marine|Separated land units, channels and submerged saddles|Author coast geometry, origin and water connectivity|014,015,022,027,040|direct|L3 protected topology; L4 exchange|Preserve small islands and effective passage widths at every consuming resolution
L30|Off-centre island divide and asymmetric lowlands|land_coast|Long highland spine nearer one coast and unequal lowland widths|Structural inheritance and drainage divide position|028,027|direct|L3 within authored geometry|Short and long drainage sides coexist without imposing their eventual climate
L31|Glacial trough/cirque relief|land_ice|Broad trough networks and steep enclosing terrain; cirques need closer evidence|Former ice flow, bedrock and glacial history|004,015,018,039|interpreted|R29 cold proxies only now; full history later|Do not use latitude alone to carve every valley into an identical U
L32|Ice-cap/ice-sheet dome|ice_surface|Broad smooth upper surface with distinct margins and outlets|Ice thickness, mass balance, flow and material behavior|018,019,039|direct|Separate field; retain existing polar rulings|Ice surface never overwrites rugged bed topography
L33|Buried bed basin and overdeepening|subglacial_bed|Lower interior or trough beneath a differently shaped ice surface|Bed geology, glacial modification and load history|017,019|direct|Separate bed field; no automatic deglaciation scenario|Below-sea-level bed under grounded ice is not automatically open ocean
L34|Outlet glaciers and coastal ice troughs|ice_coast|Convergent ice routes from a broad interior toward confined margins|Bed controls, ice flow and grounding state|018,019,039|interpreted|Ice process/material decisions required|Distinguish grounded bed contact from floating ice and open water
L35|Proglacial outwash and braided plains|land_water|Low-gradient sediment spread beyond an ice margin|Meltwater, sediment and event history; fine evidence missing in folder|015,018|contextual|Post-climate/hydrology candidate|Do not infer braid density from ice presence or create it with universal noise
L36|Moraines and inherited glacial lineations|land|Hummocky or directed residual relief crossing modern drainage|Ice extent, retreat chronology and sediment|026,029,015|contextual|Proxy-limited candidate; later history check|Keep inherited relief distinct from modern active channels
L37|Relict oversized channels and scoured corridors|land|Channels or benches poorly matched to the apparent small modern route|Past floods, ice or drainage reorganization require independent evidence|031,040|interpreted|Preserve as candidate morphology; origin deferred|Do not force all inherited terrain into the modern drainage solution
L38|Weathered gullies and lavaka-like hollows|land|Localized amphitheatre/tear-like erosion in weathered uplands; unresolved in local overview|Weathering profile, water infiltration and material failure|028|contextual|Later climate/material stage, not an image-derived default|Separate localized weathered failures from universal dendritic incision
'''

# B IDs and core/conditional/later priorities are preserved from the R30 annex.
# id | refs | evidence | controls | useful check
MARINE_ANNOTATIONS = r'''
B01|005,010,015,025,037|direct|Margin structure and author water geometry|Variable shelf width; no uniform flat terrace or pale coastal halo
B02|010,037,009|direct|Shallow province geometry and protected exchange routes|Banks do not choke required deep routes
B03|005,010,025|direct|Structure and material strength|Scarp continuity with local gullies rather than global step edges
B04|005,010|direct|Marine sediment sources and canyon graph|Connected heads and trunks without underwater rainfall assumptions
B05|005,010|interpreted|Sediment transport and receiving gradient|Levees and channel agree; avoid upstream blockage by deposition
B06|005,010|interpreted|Sediment supply, accommodation and relative event order|Depositional lobes relate to feeders and bury older relief selectively
B07|022|direct|Flank stability and collapse/deposit history|Pair scars with plausible deposits and preserve asymmetry
B08|006,008,010,024,025|direct|Sediment drape and basin accommodation|Quiet floors remain intentionally quiet
B09|006,024,025|direct|Basement structure, crust history and sediment cover|Directed fabric changes with burial instead of isotropic speckle
B10|006,024,025|interpreted|Adopted spreading style and structure|Rugged axial-valley morphology is distinct from a broad fast ridge
B11|008,024|contextual|Adopted spreading style; no strong close-up in folder|Broad axial rise is not copied from the slow-ridge profile
B12|006,024,025|direct|Ridge segmentation, transforms and relative history|Offsets link coherently across the basin and tile joins
B13|008,024,034|contextual|Reconciled subduction boundaries and depth targets|Asymmetric trough lies at the correct structural margin
B14|008,024|contextual|Margin type, deformation and sediment supply|Do not add an accretionary wedge to every trench
B15|006,008|contextual|Extension/back-arc setting must be independently established|Do not derive tectonic origin from a depression alone
B16|006,009,025|direct|Crustal province, construction/subsidence and inherited structure|Broad rises differ from cones and from continental shelves
B17|006,022,033|direct|Volcanic/erosional/subsidence history|Seamount shape supported; guyot origin needs separate history
B18|022|direct|Whole volcanic edifice and approved island geometry|Bed continuity across sea level with no concentric coastline rings
B19|007,037,039|interpreted|Former ice flow, shelf structure and sills|Overdeepened basins remain real and marine passages remain connected
B20|007,039|contextual|Ice history, shelf width and sediment supply|Fans not mandatory at every cold coast
B21|009,037|contextual|Bottom-current direction, sediment and flow obstacles|A current arrow does not establish an existing drift or its volume
B22|033|direct|Material and bed stress with adequate spatial resolution|Do not inflate labelled ripples to the model grid size
B23|010|interpreted|Carbonate material/chemistry, light and water conditions|Bank geometry can be visible without proving reef biology
B24|010|contextual|Independent buried-evaporite province and deformation history|Patchy slope relief alone does not authorize salt tectonics
B25||adopted_library|Mechanism, resolution and material still need an analogue|Record as a reference gap; depressions do not automatically imply methane
'''

# id | name | domain | features | refs | signature | controls | stage | failure to catch
DISTRICTS = r'''
D01|Alpine branching massif|land|L01,L13,L15,L16,L31|004,015,031,040|Interlocking ridge/valley hierarchy with quiet trunk floors and locally glacial overprints|Crest envelope, outlets, structure and resistant rock|L3 core; glacial overprint proxy-limited|A single roughness texture replaces ridge connectivity and valley hierarchy
D02|Collision front with high hinterland and foreland|land|L01,L06,L07,L13,L16,L17|020,021,015,013|A strong mountain front separates elevated hinterland from a broad lower receiving plain|Collision geometry, author elevation envelopes and through-going drainage|L2/L3|A ring of identical mountains surrounds a flat plateau or blocks every outlet
D03|Long marginal cordillera|land_coast|L01,L06,L08,L13,L15,L27|034,041,035|Long segmented mountain belt near a continental edge with changing width and adjacent basins|Plate setting, segment history and coast/divide position|L2/L3|Repeating the same mountain tile along an entire continent
D04|Folded trellis ridge-and-valley country|land|L03,L04,L14,L15,L16|032,015,038,016|Curved parallel ridges, long valleys and selective water gaps|Structural direction and resistance contrasts|L3 with L2 support|Dendrites cut indiscriminately across every ridge or fabric changes at tile boundaries
D05|Rounded dissected uplands|land|L02,L08,L13,L16,L38|016,029,028,034,035|Branching valleys and broad divides with less angular crest character|Base relief and structure; weathering/material overprints separately gated|L3 neutral; L38 later|Every upland becomes alpine, or all lower country is made flat
D06|Fault-block ranges and intervening basins|land|L05,L16,L17,L23|003,031,036,041|Elongated range fronts alternate with broader quieter basin floors|Extension/fault setting, floor gradients and basin identities|L2/L3; water balance L8|Basins filled into artificial drainage or every basin declared an arid playa
D07|Rift highlands and elongated lake corridor|land_lake|L05,L08,L11,L22,L13|001,002,030,035|Linked fault/highland segments and long water basins embedded in a wider plateau|Rift structure, lake surfaces, thresholds and source sediment|L2/L3 surfaces; beds L8|Rift gets collision relief or all linked lakes share one unearned level
D08|Dissected plateau and escarpment country|land|L06,L07,L13,L15,L37|011,021,031,036,040|Quiet raised remnants bordered by branching incision and steep edges|Plateau envelope, base level and inherited drainage|L3|Raising high-frequency energy destroys the plateau interior
D09|Quiet veined plain|land|L18,L13,L19|023,016,036,041,015|Low local relief with extensive subtle drainage and varied divides|Broad gradient and conservative drainage density|L3; climate density later|Either a blank flat plane or lowland covered in mountain-amplitude noise
D10|Continental river lowland|land_water|L18,L19,L13,L20|002,030,034,041,021|A connected hierarchy of large trunks and smaller tributaries links broad lowlands to multiple upland sources|Catchment graph, base level, sediment and receiving water|L3 framework; L8 flows/deltas|Each district routes independently and major rivers fail to connect
D11|Mountain-front piedmont and apron|land|L02,L13,L17,L18|004,016,021,036|Relief decays from range fronts into dissected slopes and locally depositional lowland|Authored foothill membership, material and sediment supply|L3 core; transport detail L8|A uniform collar overrides authored hill extent or blocks valley exits
D12|Intermontane valley/foreland basin|land|L16,L13,L19,L17|003,004,015,031|Comparatively quiet connected floor framed by larger relief|Floor outlet, sediment thickness and bounding structure|L3/L8|Floor deposition reverses the intended gradient or fills protected passes
D13|Lake-rich glacial lowland mosaic|land_lake|L24,L25,L36,L19|026,029,041|Many separate basins and gently varying surfaces alongside incised river corridors|Water identities and inherited relief; exact ice history provisional|L3 identities; cold proxy only; L8 beds|Priority filling removes every lake, or random pits create unapproved water bodies
D14|Rocky lake-studded shield/upland analogue|land_lake|L02,L08,L24,L25|015,026,029|Exposed irregular upland relief, lakes and narrow connections distinct from a smooth depositional plain|Bedrock structure and past glacial modification where supported|L3 morphology; geological label conditional|Treat all lake country as identical hummock noise or infer crust age from appearance
D15|Mountain fjord coast|coast|L01,L26,L27,L31,B19|015,018,034,039|High dissected land continues into branching marine troughs with thresholds|Authored inlets, cold history, bedrock and marine connectivity|L3/R29 proxies; L4 exchange|Fjords become sealed lakes, or their sills become watertight barriers
D16|Rocky coastal-range/headland mosaic|coast|L01,L27,L28,L29,L21|014,015,027,031,040,012|Headlands, bays, coastal slopes, offshore land and local lowlands align with inland structure|Coast authority, material and relative sea level|L3; wave/storm reworking later|Every coastal pixel gets the same cliff or shelf band
D17|Lowland river-mouth and lake-margin district|coast_lake|L18,L19,L20,L21,L25|016,029,034,036,041|Quiet receiving terrain interrupted by water bodies, estuaries or eligible deltas|Body identity, sediment, tides/waves and levels|L3 identity; L4/L8/L9 form selection|Marine and freshwater processes mixed, or every mouth rendered as a delta
D18|Asymmetric continental-island highlands|land_coast|L30,L02,L06,L07,L13,L27|028,027|A long off-centre divide produces narrow steep-side and broad gentle-side approaches|Approved island outline and structural spine|L3; climate contrasts deferred|A centred cone or symmetric mountain strip replaces the observed asymmetry
D19|Volcanic-edifice district|land_coast|L09,L10,L12,L13,B18,B07|022,031,040,014|One or several constructional edifices with radial/structural flanks, erosion and optional submarine continuation|Approved volcanism, event order and material stability|L2/L3; detailed Titha geometry reserved|Every volcano gets identical spokes, or marine flanks are disconnected from the island
D20|Rift-volcanic plateau with ice/coast overprints|land_coast|L06,L11,L12,L31,L32,L35|015,025,039|Iceland-style combination of constructional upland, rift structure, ice areas and dissected coast|Approved ridge/plume setting plus separate climate/ice conditions|Conditional compound template; fine details need stronger reference|Treating Iceland as one volcano, or inferring fissure/ice history from its small map symbol
D21|Ice-sheet surface and outlet system|ice_surface|L32,L34,L31|018,019,039|Smooth broad upper surface funnels into more confined outlet zones|Ice/bed separation, grounding state, material and mass balance|Separate ice field; no alteration of standing polar rulings|Smoothing the bed until it looks like the ice surface
D22|Buried basin with rugged marginal bed|subglacial_bed|L33,L01,L15,B19|017,019|Low bed interior or troughs lie behind rugged bed margins beneath an independent ice cover|Bed structure, ice loading and possible overdeepening|Bed-domain template; current model field semantics require explicit integration|Turning blue below-sea-level bed into open ocean or assuming instantaneous deglaciation
D23|Broad shelf and bank sea|marine|B01,B02,B03,B19,B23|005,009,010,015,025,037|Variable-width shallows, banks, shelf basins and deeper through-routes|Coast, shelf geometry, sill controls and material|R30 core geometry; special processes conditional|Flat shelf terrace closes the deep route or creates a uniform coastal halo
D24|Canyoned continental margin|marine|B01,B03,B04,B05,B07|005,010,022|Branching heads and gullies feed a few larger slope canyons between persistent divides|Margin structure and marine sediment sources/routes|R29/R30 margin proof|Terrestrial fill/rainfall assumptions erase basins or produce arbitrary scratches
D25|Channel-fan depositional apron|marine|B05,B06,B07,B08|005,010,022|Confined channels grade into levees, lobes, aprons and quieter receiving floor|Solid sediment budget, accommodation and event order|R29/R30 margin proof; physical transport separately validated|Budget balances but deposits block the channel or fail to bury older relief
D26|Quiet abyssal sediment plain|marine|B08,B09,B17|006,008,010,024,025|Broad subdued floor with sparse exposed highs and transitions to rough basement|Sediment cover and basin structure|R30 core|Texture goals eliminate the quietest province
D27|Spreading ridge and fracture-zone province|marine|B09,B10,B11,B12|006,008,024,025|Coherent segmented axis, offsets and flank fabric extend across multiple tiles|Adopted spreading style, structure and sediment history|R29/R30 ridge proof|Independent tiles, literal sine waves or one profile for every spreading regime
D28|Trench and forearc margin|marine|B13,B14,B15,B03|008,024,034|Long asymmetric trough and eligible adjacent ridges/basins|Reconciled subduction setting and depth targets|Conditional geography; close reference gap|Trench is placed for numerical depth extrema instead of tectonic consistency
D29|Submerged plateau/rise and bounding basins|marine|B16,B03,B08|006,009,025,037|Broad elevated submarine province with coherent margins and adjacent deep routes|Crust type, construction/subsidence and exchange context|L2 registry then L3|Every high becomes a cone or a shelf glued to the nearest coast
D30|Seamount chain and whole island foundations|marine_coast|B17,B18,B07,B08|006,022,033|Unequal edifices, gaps, asymmetrical flanks and debris aprons on a deeper background|Approved track/edifice history and authored islands|R30 conditional; Titha detail reserved|Chain drawn as evenly spaced identical cones or new islands emerge unintentionally
D31|Polar ridge-basin-sill complex|marine|B01,B16,B19,B20,B08|007,009,025,037,039|Shelves and separated deep basins join through sills and ridge-controlled pathways|Polar metric, complete cap coverage and exchange controls|R30 core geometry; glacial additions conditional|Last-row stretching, omitted cap area or isolated basins in the circulation grid
D32|Topographically steered exchange corridor|functional_overlay|B01,B02,B03,B16,B19|009,025,037|A coastal/shelf-edge deep route and gates organize desired flow beside basins and plateaus|Wetted width, sill, cross-section, rotation and actual L4 circulation|R30 northern intent; validate at L4|Bed appearance is called proof of warm inflow, or the gate becomes a wall
D33|Bottom-current drift/bedform province|marine_process_overlay|B21,B22|009,033,037|Directional depositional or scoured relief organized along bottom-flow pathways|Flow stress/direction, grain properties and sediment supply|Conditional later; arrow maps are context only|Slope-down transport is used for every current-driven feature
D34|Deforming sediment/salt minibasin slope|marine|B24,B03,B04,B07|010|Local highs and basins redirect channels within an otherwise different margin|Buried evaporites/deformation must be independently authorized|Conditional; causal interpretation not measured from image|Gulf-like roughness is copied globally without its substrate
D35|Glacial trough-mouth depositional margin|marine|B19,B20,B05,B06|007,039|An ice-carved shelf route connects to eligible offshore sediment accumulations|Ice history, shelf form and sediment source|Conditional later; detailed fan evidence weak|Every polar trough gets a fan regardless of sediment or shelf geometry
D36|Carbonate bank and reef-associated complex|marine_coast|B02,B23,L29|010|Broad banks and localized rims/patches/lagoon-like depressions where supported|Chemistry, material, light, turbidity and water conditions|Conditional; no species/ecology commitments|Warm shallow water alone is treated as sufficient for reef construction
'''

# id | name | district ids | refs | composition lesson | limitations
COMPOSITES = r'''
C01|Alps and foreland|D01,D11,D12,D10|004,015|A curved range, foothills and quiet receiving floor form one connected drainage system|Not every steep valley is glacial; amplitudes still come from Cearoi's approved anchors
C02|Himalaya–plateau–foreland|D02,D08,D10,D11|020,021|Contrast a high hinterland with a strong mountain front and a lower receiving basin|Use the exaggerated illustration for composition and the neutral relief for corroboration
C03|Madagascar-style asymmetric island|D18,D05,D08,D09,D16|028|Keep an off-centre spine, unequal coastal lowlands and unequal drainage-side lengths|The map supports asymmetry; wet/dry sides and fine weathering await climate/material evidence
C04|Iceland-style compound island|D20,D21,D15,D23,D27|015,025,039|Treat rift/volcanic construction, ice, carved margins and the surrounding ridge as compatible layers|Folder coverage is overview-only; fissures, lava fronts and outwash details need dedicated references before calibration
C05|Greenland bed–ice–fjord system|D22,D21,D15,D23,D31|017,018,019,039|One place has different valid bed, ice-surface and marine-margin district descriptions|Never sum or substitute these fields indiscriminately; exposed-bed rendering is not future coastline
C06|Andean continental mosaic|D03,D08,D10,D05,D15,D17|034|A long edge cordillera coexists with plateau segments, giant lowland drainage, older-looking uplands and a dissected southern coast|Climate and geology are not uniquely diagnosed from the green/brown palette
C07|African plateau–basin–rift mosaic|D05,D07,D08,D10,D03|001,002,030,035|Large uplands and basin drainage are interrupted by isolated massifs and a rift/lake corridor|No blanket desert texture; exact tectonic origin and surface material require separate inputs
C08|European multi-basin/peninsula mosaic|D01,D04,D08,D09,D12,D14,D15,D16,D23|012,013,015|Many different mountain styles coexist with extensive lowlands, lake country, peninsulas and enclosed seas|Use the labelled physical map to check illustrative maps; political borders do not define districts
C09|Washington/Oregon district contrast|D01,D08,D09,D12,D16,D19|031,040|Alpine ranges, volcanic peaks, quiet valleys, plateaus and a complex coast fit within one regional sheet|Districts are not synonymous with whole states or generic elevation bands
C10|Norwegian/northern Atlantic exchange setting|D23,D29,D31,D32|009,025,037|Depth routes, shelves, plateaus, basins and gates should be assessed together with currents|Earth arrows illustrate the mechanism; Cearoi L4 must demonstrate its own intended warm route
C11|Hawaiian edifice-to-abyss system|D19,D24,D25,D26,D30|022|Each island is the top of a larger asymmetric submarine mountain with sediment/collapse history|Do not assign that exact history to Titha or proliferate hotspots
C12|United States continental contrast|D01,D03,D04,D06,D08,D09,D10,D13,D17,D19|041|Continental variety includes quiet expanses and systematic transitions, not only high-detail patches|Separate inset geography and do not derive district quotas from how often a reference is repeated
'''

# id | name | districts | relation to approved work | success criterion
CHECKS = r'''
T01|Alpine network hierarchy|D01|R29 alpine case|Connected main crests, branching tributaries, quiet trunk floors and preserved named crest controls
T02|Folded structure and drainage|D04|R29 folded-trellis case|Parallel curved ridges and selective connected water gaps; no grid-aligned replacement fabric
T03|Plateau dissection|D08|R29 plateau-edge case|Incision articulates the edge while leaving recognizable quiet interior remnants
T04|Subtle plains detail|D09|R29 quiet-plain case|Continuous low-amplitude drainage without mountain texture or complete flattening
T05|Volcanic identity|D19|R29 volcanic-cone case|Irregular radial/structural flanks retain edifice identity and authorized magnitude
T06|Large-water-body margins|D13,D16,D17|R29 lake/coastal case|Correct marine/freshwater identity, protected shore, legal ports and stable small connections
T07|Minith and exchange gates|D23,D32|R29/R30 real-control marine P1|Effective width, sill and cross-section survive every consuming grid; no false diagonal connection
T08|Shelf–canyon–fan continuity|D24,D25,D26|R29/R30 synthetic marine P2|Connected sediment route and eligible deposits coexist with genuine basins and quiet floors
T09|Ridge–transform–abyss continuity|D27,D26|R29/R30 synthetic marine P3|Ridge segmentation, offsets, flank fabric and burial remain coherent across seams
T10|Off-centre island asymmetry|D18|Optional catalogue regression|Unequal slopes, coastal-lowland widths and drainage-side lengths survive smoothing/refinement
T11|Compound volcanic/glacial island|D20,D21,D15|Optional later geology/ice case|Independent construction, ice and erosion histories combine without one overwriting all others
T12|Bed/ice/water semantic separation|D21,D22,D31|Proposed contract fixture|Bed, thickness, ice surface, grounding and marine mask stay distinct; grounded relation checked only where valid
T13|Continental district continuity|D03,D05,D09,D10|Later mosaic review|Large trunks cross district boundaries correctly and quiet regions retain their role at overview scale
T14|Sharp and gradual district boundaries|D04,D08,D11,D16|Proposed seam fixture|Real scarps may remain sharp; arbitrary recipe borders do not create steps or stop streams
T15|Metric and scale robustness|D15,D23,D27,D31|Use existing polar/shared-boundary gates|Physical dimensions survive latitude, rotation, wrap and downsampling; unresolved features are declared
T16|Material/process eligibility|D20,D33,D34,D35,D36|Optional conditional-family check|No salt, reef, ice-history or current-driven process is silently enabled from visual resemblance alone
T17|Reference-artifact rejection|D01,D09,D26,D27|Review gate across existing cases|Watermarks, labels, DEM survey seams, contour bands and political borders do not become terrain
T18|Within-class diversity and quiet controls|D01,D05,D08,D09,D26|Review gate; bounded variants only|Candidates differ through structure and parameters while retaining class identity; roughness is not maximized
'''

SCIENCE_SOURCES = [
    {'id':'S01','title':'NPS: Physiographic Provinces','url':'https://www.nps.gov/subjects/geology/physiographic-provinces.htm','supports':'District concept based on landform/process/structure relationships rather than political boundaries.'},
    {'id':'S02','title':'NPS: Valley and Ridge Province','url':'https://home.nps.gov/articles/valleyandridgeprovince.htm','supports':'Folded/tilted structural terrain and trellis drainage; L03/L14/D04.'},
    {'id':'S03','title':'NSIDC: BedMachine Greenland v3 documentation','url':'https://nsidc.org/data/idbmg4/versions/3','supports':'Separate bed, surface, ice thickness and masks; cited for the 2017-era fields, not as the current dataset recommendation.'},
    {'id':'S04','title':'Icelandic Meteorological Office: volcanic systems','url':'https://en.vedur.is/volcanoes/about-volcanoes/','supports':'Central volcano and/or fissure-swarm architecture; contextual Iceland template, not a local-image observation.'},
    {'id':'S05','title':'USGS: subglacial volcanoes in Iceland','url':'https://www.usgs.gov/publications/degassing-and-differentiation-subglacial-volcanoes-iceland','supports':'Interaction of volcanic construction with ice; does not establish a Cearoi ice history.'},
    {'id':'S06','title':'NASA: Madagascar’s Muddy Rivers','url':'https://science.nasa.gov/earth/earth-observatory/madagascars-muddy-rivers/','supports':'Highland sediment sources, rivers and lavaka weathering/gully context; fine gullies are not resolved in REF-028.'},
    {'id':'S07','title':'NPS: Basin and Range versus Colorado Plateau','url':'https://www.nps.gov/para/learn/nature/parashant-a-boundary-between-geologic-provinces.htm','supports':'Distinguishes faulted basins/ranges from comparatively coherent uplifted plateau structure.'},
    {'id':'S08','title':'Icelandic Meteorological Office: rift and volcanic zones','url':'https://www.vedur.is/skjol/01001.pdf','supports':'Ridge/extension and plume context for Iceland compound template; not an adopted Cearoi placement.'},
]

def parse(text, columns):
    result=[]
    for line in text.strip().splitlines():
        values=[v.strip() for v in line.split('|')]
        if len(values)!=len(columns):
            raise ValueError(f'Expected {len(columns)} fields, got {len(values)}: {line}')
        result.append(dict(zip(columns,values)))
    return result

def ref_ids(value):
    return [f'REF-{int(v):03d}' for v in value.split(',') if v]

def ids(value):
    return [v for v in value.split(',') if v]

def access(path):
    return Path('\\\\?\\'+str(path.absolute())) if os.name=='nt' else path

def sha(path):
    return hashlib.sha256(access(path).read_bytes()).hexdigest()

def link(label,path):
    return f'[{label}](<{path.as_posix()}>)'

def build():
    inventory=json.loads(INVENTORY.read_text(encoding='utf-8'))
    refs={row['id']:dict(row) for row in inventory['references']}
    notes=parse(REFERENCE_NOTES,['number','subject','kind','observation','caution','district_ids'])
    for item in notes:
        rid=f"REF-{int(item.pop('number')):03d}"
        item['district_ids']=ids(item['district_ids'])
        item['review_method']='Visual contact-sheet inspection; selected originals and previous review observations used for closer checks.'
        refs[rid].update(item)
    land=parse(LAND_FEATURES,['id','name','domain','signature','controls','reference_ids','evidence','stage_gate','robustness_check'])
    for row in land: row['reference_ids']=ref_ids(row['reference_ids'])
    marine_notes={r['id']:r for r in parse(MARINE_ANNOTATIONS,['id','reference_ids','evidence','controls','robustness_check'])}
    annex=ROOT/'ChatGPT/CEAROI_BATHYMETRIC_DETAIL_PROPOSAL_2026-09-20.md'
    marine=[]
    for line in annex.read_text(encoding='utf-8').splitlines():
        if not re.match(r'^\| B\d\d \|',line): continue
        fid,name,signature,priority=[v.strip() for v in line.strip('|').split('|')]
        row={'id':fid,'name':name,'domain':'marine','signature':signature,
            'adopted_priority':priority,'authority':'R30 marine annex; no new location authorized',
            'stage_gate':f'R30 {priority.lower()}; apply process-specific eligibility'}
        row.update(marine_notes[fid])
        row['reference_ids']=ref_ids(row['reference_ids'])
        marine.append(row)
    features=land+marine
    districts=parse(DISTRICTS,['id','name','domain','feature_ids','reference_ids','signature','controls','stage_gate','failure_to_catch'])
    for row in districts:
        row['feature_ids']=ids(row['feature_ids'])
        row['reference_ids']=ref_ids(row['reference_ids'])
        row['status']='reference_template_unplaced'
        row['membership_note']='Compatible ingredients, not a requirement to apply every feature; conditional features retain their individual gates.'
    composites=parse(COMPOSITES,['id','name','district_ids','reference_ids','composition_lesson','limitations'])
    for row in composites:
        row['district_ids']=ids(row['district_ids']); row['reference_ids']=ref_ids(row['reference_ids'])
    checks=parse(CHECKS,['id','name','district_ids','plan_relation','success_criterion'])
    for row in checks:
        row['district_ids']=ids(row['district_ids']); row['execution_status']='not_run_by_this_catalogue'
    for row in features: row['dimensional_parameters']=None
    # Science IDs supplement, never replace, the image evidence.
    science_by_feature={'L03':['S02'],'L04':['S02'],'L05':['S07'],'L06':['S07'],
        'L11':['S04','S08'],'L12':['S04'],'L14':['S02'],'L32':['S03'],
        'L33':['S03'],'L34':['S03'],'L38':['S06']}
    for row in features:
        row['scientific_context_ids']=science_by_feature.get(row['id'],[])
        if row['id'].startswith('B'):
            row['scientific_context_document']='ChatGPT/CEAROI_BATHYMETRIC_DETAIL_PROPOSAL_2026-09-20.md, sections 1, 3 and 5'
    catalogue={'_meta':{'schema_version':'1.0','producer':Path(__file__).name,
        'created_utc':datetime.now(timezone.utc).isoformat(), 'status':'reference_catalogue_proposal',
        'authority':'R29 district derive-and-correct; R30 marine annex; no production classification or new canon',
        'inventory_sha256':sha(INVENTORY),'curation_script_sha256':sha(Path(__file__)),
        'method':'Manual visual morphology review with explicit process uncertainty; no elevation inversion, quantitative calibration or terrain generation',
        'source_snapshot':'reference_inventory_v2.json project_source_sha256 and source_snapshot/'},
        'evidence_codes':{'direct':'Visible morphology at supplied image scale; cause and magnitude are not thereby established.',
            'interpreted':'Plausible landform interpretation with visible supporting pattern; needs geology/history or profiles to confirm.',
            'contextual':'Source region/process context supports the candidate; supplied raster does not resolve the diagnostic detail.',
            'adopted_library':'Retained from R30 catalogue despite missing a strong local visual example.'},
        'references':list(refs.values()),'features':features,'districts':districts,
        'composite_examples':composites,'robustness_cases':checks,'scientific_sources':SCIENCE_SOURCES,
        'district_instance_contract':{
            'district_instance_id':'Stable geographic ID independent of class name and raster component number',
            'class_id':'Dxx primary substrate class; may be null while unresolved',
            'domain':'land bed, marine bed, lake bed, ice surface or explicitly named process overlay',
            'geometry':'Mask/geometry reference and hash; never supplied by this catalogue',
            'status':'derived_candidate / author_corrected / validated / author_accepted',
            'authority':'Ruling IDs and Fixed/Preferred/Discover requirements',
            'evidence':'REF IDs plus qualitative locator, interpretation confidence and any measured DEM source',
            'ingredients':'Feature IDs with required/optional/deferred status; separate bed, cover and process layers',
            'physical_parameters':'Values in physical units with sources; null until calibrated or authorized',
            'structure':'Direction fields, ridge graph and relative geological/event history',
            'water_contract':'Body IDs, shore identity, drainage ports, outlets and protected passages',
            'material_contract':'Bedrock, sediment, ice/grounding and unresolved illiriac dependencies',
            'boundary_contract':'Neighbour IDs; sharp or gradual transition; shared cross-boundary graphs',
            'reproducibility':'Seed, generation, input hashes, operators, supported resolution and invalidation dependencies',
            'validation':'Selected Txx checks, quiet controls, visual plates and acceptance state'},
        'coverage_rules':[
            'Catalogue inclusion is not permission to place the feature on Cearoi.',
            'A continent contains multiple districts; an analogue country is not a single recipe.',
            'Primary substrate districts may form a partition; ice, sediment and circulation overlays are not forced into that partition.',
            'Do not infer climate, rock age, material strength or ecological outcome from a colour palette.',
            'Keep the R30 B01-B25 IDs unchanged and append new IDs rather than renumbering.',
            'No quotas for number of feature types per tile; intentional quiet areas count as successful coverage.',
            'Numeric feature-width and relief targets require a suitable measured source or approved candidate, not stock-image pixels.']}
    validate(catalogue,inventory)
    with (OUT/'feature_district_catalogue_v1.json').open('x',encoding='utf-8') as stream:
        json.dump(catalogue,stream,indent=2,ensure_ascii=False)
    write_document(catalogue)
    verification={'_meta':{'producer':Path(__file__).name,'verified_utc':datetime.now(timezone.utc).isoformat()},
        'reference_count':len(refs),'land_coast_ice_feature_count':len(land),'marine_feature_count':len(marine),
        'district_count':len(districts),'composite_count':len(composites),'robustness_case_count':len(checks),
        'references_unchanged':all(sha(Path(r['absolute_path']))==r['sha256'] for r in refs.values()),
        'document_sha256':sha(DOC),'catalogue_sha256':sha(OUT/'feature_district_catalogue_v1.json'),
        'foreign_keys_unique_ids_and_coverage':'pass','no_production_changes':'This script writes only the new ChatGPT catalogue and documentation.',
        'numerical_model_tests':'Not run; checks are reference/contract proposals.'}
    with (OUT/'catalogue_validation_v1.json').open('x',encoding='utf-8') as stream:
        json.dump(verification,stream,indent=2,ensure_ascii=False)
    print(json.dumps(verification,indent=2,ensure_ascii=False))

def validate(cat,inventory):
    groups=['references','features','districts','composite_examples','robustness_cases','scientific_sources']
    for group in groups:
        values=[r['id'] for r in cat[group]]
        assert len(values)==len(set(values)),group
    rid={r['id'] for r in cat['references']}; fid={r['id'] for r in cat['features']}; did={r['id'] for r in cat['districts']}
    assert len(rid)==41 and len(fid)==63 and len(did)==36
    assert {r['id'] for r in cat['features'] if r['id'].startswith('B')}=={f'B{i:02d}' for i in range(1,26)}
    for row in cat['features']+cat['districts']+cat['composite_examples']:
        assert set(row['reference_ids'])<=rid,row['id']
    for row in cat['districts']: assert set(row['feature_ids'])<=fid,row['id']
    for row in cat['references']+cat['composite_examples']+cat['robustness_cases']:
        assert set(row['district_ids'])<=did,row['id']
    assert all('subject' in r for r in cat['references'])
    assert rid==set().union(*(set(r['reference_ids']) for r in cat['districts']))
    assert all(sha(Path(r['absolute_path']))==r['sha256'] for r in cat['references'])
    assert all(r['dimensional_parameters'] is None for r in cat['features'])

def write_document(cat):
    # Prose and tables are generated from the same records as the JSON.
    intro=(ROOT/'ChatGPT/physical_model/scripts/feature_district_catalogue_intro_20260920_v1.md').read_text(encoding='utf-8')
    lines=[intro.rstrip(),'','## Feature classification list','',
        'These are reusable ingredients. The reference IDs link to the image register below. Direct evidence means visible form, not proof of its cause. Interpreted and contextual entries retain their stated gates. No physical dimensions were calibrated from the pictures.','']
    for heading,prefix in [('Land, water margins and ice: L01–L38','L'),('Marine features: B01–B25, IDs retained from R30','B')]:
        lines += [f'### {heading}','','| ID / feature | Recognizable form | Evidence / references | Physical controls and model check |','|---|---|---|---|']
        for f in cat['features']:
            if not f['id'].startswith(prefix): continue
            refs=', '.join(f['reference_ids']) or 'No strong local example'
            priority=f"; {f['adopted_priority']}" if 'adopted_priority' in f else ''
            lines.append(f"| **{f['id']} — {f['name']}**{priority} | {f['signature']} | {f['evidence']}: {refs} | {f['controls']}. **Check:** {f['robustness_check']}. **Gate:** {f['stage_gate']}. |")
        lines.append('')
    lines += ['## District classification list','','A district is a compatible arrangement of features, not a fixed-size tile, biome or political region. Ingredients are eligible options; conditional ingredients do not become mandatory because a district lists them. D21/D22 describe different vertical domains, and D32/D33 are functional/process overlays rather than mutually exclusive substrate classes.','']
    for d in cat['districts']:
        lines += [f"### {d['id']} — {d['name']}",'',d['signature']+'.','',
            f"**Ingredients:** {', '.join(d['feature_ids'])}. **References:** {', '.join(d['reference_ids'])}.",
            f"**Controls:** {d['controls']}. **Stage:** {d['stage_gate']}.",
            f"**Failure to catch:** {d['failure_to_catch']}.",'']
    lines += ['## Regional combinations: variety across neighbouring districts','','| Example | District combination | What to borrow | Limit |','|---|---|---|---|']
    for c in cat['composite_examples']:
        lines.append(f"| **{c['id']} — {c['name']}** ({', '.join(c['reference_ids'])}) | {', '.join(c['district_ids'])} | {c['composition_lesson']} | {c['limitations']} |")
    lines += ['','## Robustness and variety checks','','T01–T09 map to the existing six land cases and three marine proofs; they are not additional runs. T10–T18 are proposed focused checks or later review cases. No numerical model test was run for this catalogue.','',
        '| ID / check | Districts | Relation to current plan | Success criterion |','|---|---|---|---|']
    for c in cat['robustness_cases']:
        lines.append(f"| {c['id']} — {c['name']} | {', '.join(c['district_ids'])} | {c['plan_relation']} | {c['success_criterion']} |")
    lines += ['','## Image-by-image reference register','','All 41 images were visually inspected in labelled contact sheets; selected originals were inspected more closely, with earlier reviews retained. The source images are unchanged. The inventory records native sizes and hashes; IDs are fixed for this catalogue and future additions should append. REF-041 was recovered by the long-path-safe inventory check, preventing a Windows filename-length omission.','']
    for r in cat['references']:
        image_link=link(r['relative_path'],Path(r['absolute_path']))
        lines += [f"### {r['id']} — {r['subject']}",'',image_link,
            f"**Kind:** {r['kind']}; {r['width']}×{r['height']} px"+(f"; earlier ID {r['prior_bathymetry_id']}" if r.get('prior_bathymetry_id') else '')+'.',
            f"**Use:** {r['observation']}. **Districts:** {', '.join(r['district_ids'])}.",
            f"**Caution:** {r['caution']}.",'']
    lines += ['## Reusable data and provenance','',
        '- '+link('Machine-readable feature/district catalogue',OUT/'feature_district_catalogue_v1.json'),
        '- '+link('Complete image inventory with hashes',INVENTORY),
        '- '+link('Catalogue generator and curated records',Path(__file__)),
        '- '+link('Verification record',OUT/'catalogue_validation_v1.json'),
        '- Contact sheets: '+', '.join(link(f'{i}',OUT/f'contact_{i:02d}.jpg') for i in range(1,8))+', '+link('long-filename supplement',OUT/'contact_supplement_v2.jpg'),
        '', 'The JSON contains full controls, evidence levels, stage gates, composition examples, check IDs and a district-instance contract. It is a reference library with unplaced templates, not an adopted district mask. Root authority files and production model arrays were not edited.','',
        '## Primary scientific context','',
        'Most entries derive from the local images. The following sources support process distinctions that cannot safely be inferred from rendered colour and shading. They supplement rather than authenticate the provenance of the supplied images. Marine process sources remain linked beside the relevant explanations in the R30-adopted marine annex.','']
    for s in cat['scientific_sources']:
        lines.append(f"- **{s['id']}** [{s['title']}]({s['url']}): {s['supports']}")
    with DOC.open('x',encoding='utf-8') as stream: stream.write('\n'.join(lines)+'\n')

if __name__=='__main__': build()
