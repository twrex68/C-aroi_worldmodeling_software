# Runner 2: catalogue 15-20 candidates per bank

Read the full instructions, the accepted signature card and bank task card. Write only your assigned `catalogue/BANK_ID/` folder. Catalogue and publication searches are allowed; no fine raster acquisition or image layout is allowed. Numerical inspection or payload fetching belongs to Runner 3 under an owned job.

**Copy-ready assignment:**

> Build a geographically varied 15-20-candidate longlist for each assigned bank using accepted signatures, retained inventory, reachable provider catalogues and global screening-layer metadata. Verify claims with primary sources. Deliver exact proposed footprints, access risks, core/context sketches, a transparent provisional score and explicit gaps. Stop before downloads and before presenting any proposed source as qualified.

Combine the three required routes: (a) retained windows, flagged for cross-category reuse; (b) assembly-brief providers, prioritizing demonstrated endpoints; (c) global screening catalogues such as HydroLAKES, HydroBASINS, Geomorpho90m/geomorphons and published structural outlines. Trace every global-layer suggestion to the exact product and its coverage/scale. A familiar place name alone is not a screen. Do not download whole global layers to answer a bounded question.

Every candidate record contains:

- Stable `candidate_id`, `bank_id`, landscape name, country, continent, geographic parent region, physical landscape identity and reuse links to existing candidate IDs.
- Centre in decimal latitude/longitude, proposed study and context polygons or reproducible geodesic rectangle specification, CRS/geometry basis, gross area and separately known eligible area. Use a 50 x 50 km study window as a starting proposal (2,500 km2), with about 65 x 65 km context; adapt explicitly when a landform needs a different window while keeping each eventual example within 1,000-5,000 km2. Context is not an extra example. Retained footprint boundaries are preserved until an approved proposal changes them.
- Provider, dataset/product/version, catalogue URL, native/effective support, DTM/DSM classification, CRS, vertical datum, acquisition date, licence and access protocol. Unverified metadata is `unknown`, not inferred from a service's output pixel spacing.
- Actual access status and dated evidence: retained numeric coverage, catalogue verified, bounded endpoint verified, login required, partial coverage, protocol failure or unavailable. The old France/England/Poland/Japan failures remain explicit; a new success must be demonstrated for the exact product/footprint.
- Land-cover, canopy, works, water and alteration burden; imagery product/date/availability; proposed core/context sketch and adjacent types; reason the signature is expressed and important confounders.
- Ordinal score with evidence per dimension: signature fit, support/lineage, access, and diversity contribution. Use 0 unavailable/contradicted, 1 uncertain, 2 plausible evidence, 3 directly supported. Scores rank discovery effort, not qualification. Missing evidence is not zero-quality terrain, and a high total cannot override a failed licence, coverage or scientific gate.
- Proposed status (`preferred`, `reserve`, `gap`, `reject`), reason, evidence IDs and outstanding Stage 4 checks.

Prefer 7-15 distinct regional examples for the proposed roster, with at least three continents where possible. The 15-20 longlist allows alternatives, not a change to bank size. Neighbor crops, adjacent tiles and two names for the same landscape do not create distinct examples. Record shared parent regions and provider concentration; test whether collapsing a related pair changes count/spread. Iconic landforms may provide context, but should not be recognizable copied cores.

T6 cannot be invoked simply because the first searches failed. Write a per-bank search log across relevant continents/providers, distinguish a real absence of open bare-earth coverage from an access/protocol problem, and compare alternatives already allowed by the author's source-confidence policy. Even when the eventual exception applies, at least five **qualified** examples and 10,000 km2 are required. No count or size is qualified at the catalogue stage.

Deliver `LONG_LIST.json`, `CATALOGUE_NOTES.md`, `SEARCH_LOG.json`, and `PAYLOAD_PROPOSAL.json` for only needed screening inputs. Include a provider-register delta rather than claiming to edit the inaccessible living register. The integrator deduplicates payload requests across banks before releasing any fetch.
