# Computational terrain literature

Date: 30 November 2026. Track: Physical Model, L0-L8.
Phase B reference, pending the author's A+B checkpoint. No architecture or
implementation is selected by this document.

The [inventory/bibliography checkpoint](CEAROI_PHYS_LOG_audit-checkpoint_v1.md)
is now prepared for author review with the original-text gaps listed. The
author's latest direction permits delivery with explicit limitations instead
of further source-ledger expansion. Its section4 adds three targeted NASA/NIST
engineering and AI-risk references, separate from the49 terrain records below.
Only relevant sections were checked; no whole-document ingestion is claimed.
The obsolete NASA NPR7150.2C page and the SWE-027 page's403 response were
excluded as substantive support. No source gap is relabelled as complete.

## Reading this reference

This file and its linked annotation files form one reference package. The
annotations contain the requested plain-language summaries, algorithms,
demonstrated scales, inputs, applicability and limitations. Keeping each
annotation in one place avoids inconsistent duplicate summaries. Full text,
indexed text, abstract-only access and unverified claims are distinguished.
An access limitation is evidence debt, not permission to fill in a method from
memory. Bibliographic verification is not numerical reproduction.

The [graphics annotations](CEAROI_PHYS_REF_graphics-literature-evidence_v1.md)
contain fifteen records, fourteen substantive primary-method readings and
one explicitly partial super-resolution reading. The
[process reference](CEAROI_PHYS_REF_geomorphology-erosion_v1.md) indexes
thirty-three process, framework, routing and validation records. The review
below adds the field map. These counts identify records, not forty-nine
independent proofs that a planetary terrain generator works.

## L00. Field map

Eric Galin, Eric Guérin, Adrien Peytavie, Guillaume Cordonnier, Marie-Paule
Cani, Bedřich Beneš and James Gain (2019), *A Review of Digital Terrain
Modeling*, Computer Graphics Forum 38(2), 553-577.
[DOI and publisher record](https://doi.org/10.1111/cgf.13657),
[retained primary author PDF source](https://www.cs.purdue.edu/cgvlab/www/resources/papers/Galin-Computer_Graphics_Forum-2019-A_Review_of_Digital_Terrain_Modeling.pdf).
The supplied seed's Argudo attribution is corrected against the title page.

The review separates procedural construction, process simulation and
example-based synthesis. Its algorithmic survey compares representations,
landform variety, perceptual and geomorphic realism, authoring, extent,
sampling precision and cost. Required inputs differ: feature controls and
functions, process states and forcing, or measured exemplar data. Reported
scale tables cover local rock forms through continental constructions, with
different detail and consistency limits, rather than a single demonstrated
planetary solver. For Cëaroi it supplies an evaluation framework across terrain
and L8, including the distinction between convincing local relief and coherent
drainage. It identifies mixed landforms and simultaneous large and small
features as difficult cases; neither denser sampling nor an erosion label
settles realism. Earth material constants are not transferred to illiriac rock.

Access evidence: full primary PDF retained, 25 pages, SHA-256
`ab17fca127c660c7e28fcd0a61bc9f60501a21bc5ce72ac86a153397231dd3ab`.
Text sections 1-7 read; comparison tables 1-4 and Figures 26, 33 and 34
visually inspected from PDF pages 14, 18, 20, 21 and 22. Bibliography entries
are discovery leads unless individually annotated below. Extracted equations
are checked against primary process papers before use: OCR and notation can
change signs or units.

Retained PDF and extraction:
`F:/LP-terrain/ChatGPT/world_model/evidence/au121/star_r1/out/`.
Rendered source pages and identities:
`F:/LP-terrain/ChatGPT/world_model/evidence/au121/visual_r1/out/`.
Both owned jobs exited successfully with no terrain generation.

## Computational annotations

| ID | Verified work | Annotation and access record |
|---|---|---|
| G01 | Génevaux et al., hydrology-based procedural terrain, 2013 | [Record G01](CEAROI_PHYS_REF_graphics-literature-evidence_v1.md#g01-hydrology-based-procedural-construction) |
| G02 | Cordonnier et al., tectonic uplift and fluvial erosion, 2016 | [Full annotation file, G02](CEAROI_PHYS_REF_graphics-literature-evidence_v1.md) |
| G03 | Cordonnier et al., subsurface-geology mountain sculpting, 2018 | [Full annotation file, G03](CEAROI_PHYS_REF_graphics-literature-evidence_v1.md) |
| G04 | Musgrave, Kolb and Mace, 1989 | [Full annotation file, G04](CEAROI_PHYS_REF_graphics-literature-evidence_v1.md) |
| G05 | Mei, Decaudin and Hu, GPU hydraulic erosion, 2007 | [Full annotation file, G05](CEAROI_PHYS_REF_graphics-literature-evidence_v1.md) |
| G06 | Šťava et al., interactive layered erosion, 2008 | [Full annotation file, G06](CEAROI_PHYS_REF_graphics-literature-evidence_v1.md) |
| G07 | Schott et al., large-scale interactive erosion, 2023 | [Full annotation file, G07](CEAROI_PHYS_REF_graphics-literature-evidence_v1.md) |
| G08 | Schott et al., multi-scale erosion amplification, 2024 | [Full annotation file, G08](CEAROI_PHYS_REF_graphics-literature-evidence_v1.md) |
| G09 | Guérin et al., conditional GAN authoring, 2017 | [Full annotation file, G09](CEAROI_PHYS_REF_graphics-literature-evidence_v1.md) |
| G10 | Argudo et al., orometry-based synthesis, 2019 | [Full annotation file, G10](CEAROI_PHYS_REF_graphics-literature-evidence_v1.md) |
| G11 | Zhou et al., DEM patch synthesis, 2007 | [Full annotation file, G11](CEAROI_PHYS_REF_graphics-literature-evidence_v1.md) |
| G12 | Argudo et al., imagery-conditioned super-resolution, 2018 | [Full author-paper annotation, G12](CEAROI_PHYS_REF_graphics-literature-evidence_v1.md) |
| G13 | Hu et al., multiple-point-statistics super-resolution, 2024 | [Partial-access annotation, G13](CEAROI_PHYS_REF_graphics-literature-evidence_v1.md) |
| G14 | Tzathas et al., analytical erosion, 2024 | [Full annotation file, G14](CEAROI_PHYS_REF_graphics-literature-evidence_v1.md) |
| G15 | Yang et al., Arenite sandstone mechanics, 2025 | [Full annotation file, G15](CEAROI_PHYS_REF_graphics-literature-evidence_v1.md) |

Frameworks, solver numerics, transport, routing, depressions, glaciation,
wind, coasts, weathering, mass movement, karst and landform statistics are
indexed in the [companion process reference](CEAROI_PHYS_REF_geomorphology-erosion_v1.md).
Installed Landlab source evidence is version-specific. Author software
repositories cited by papers have not thereby been compiled, benchmarked,
licensed for every proposed use, or adopted into this project.

## Search and access record

The [earlier author article-list access record](CEAROI_PHYS_REF_author-article-access_v1.md)
keeps introductory articles, linked chapters and unavailable pages separate
from the primary research annotations. It explicitly records the inaccessible
signed ScienceDirect asset and incomplete chapter/link coverage.

The author's exact starting query was attempted at
[Google Scholar](https://scholar.google.com/scholar?hl=en&as_sdt=0%2C6&q=how+to+computationally+generate+terrain+and+maps&btnG=).
The web tool could not retrieve that endpoint. The exact search terms and
adjacent queries were therefore searched through available web search, then
followed to publishers, author pages, university repositories and official
software documentation. No Scholar result ranking or citation count is claimed.
Adjacent searches covered landscape evolution models, terrain amplification,
fluvial erosion simulation, procedural hydrology, DEM super-resolution and
uplift-erosion synthesis. Access dates in the individual records are
30 November 2026.

Primary access logs and downloaded originals are retained under
`F:/LP-terrain/ChatGPT/world_model/evidence/au121/` with hashes. Failed
publisher, repository and author routes are recorded alongside successful
routes. The SoftwareX Badlands 2016 original was subsequently recovered as
indexed author-uploaded full text and read through its references; its separate
Computers & Geosciences companion remains partial. Braun and Willett 2013,
Tucker and Hancock 2010, Strahler's original 1952 text, and the Hu 2024 super-resolution method retain the precise access
limitations stated in their annotations. Accessible later explanations are
identified separately and do not masquerade as readings of those originals.

The later G12 recovery used the public author-linked download, retained its
exact PDF and read all ten pages. Its rendered architecture, comparison
figures and results tables were inspected separately from text extraction.
The [recovery record](CEAROI_PHYS_LOG_primary-paper-recovery_v1.md) records
custody and unsuccessful checks without changing the remaining access grades.

## Interpretation boundaries for subsequent audit phases

Each later comparison must cite the applicable annotation and distinguish
published demonstration, local implementation, numerical reproduction,
scientific calibration and author acceptance. The approved F3 construction
is project evidence, not a published physical validation. Uniform parameters,
periodic forcing or initial perturbations can be legitimate model choices;
their adequacy depends on the represented process, scale and measured output.
An isolated successful operator does not establish the required combined
landforms, global consistency or seasonal location queries.

No constants, terrain architecture, source-use expansion or physics/illirium
inference are adopted here. The required A+B author review and then Phase C
remain separate gates.
