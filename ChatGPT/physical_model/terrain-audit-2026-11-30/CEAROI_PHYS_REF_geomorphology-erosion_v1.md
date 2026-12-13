# Geomorphology and erosion reference

Physical Model, L0-L8. Version 1, 30 November 2026. This is a Phase B literature reference for the author's terrain audit. It records scientific evidence, numerical scope and unresolved material assumptions. It does not choose an architecture, adopt parameters, accept terrain, change authored geography or declare Phases A or B complete.

Current review boundary: the [inventory/bibliography checkpoint](CEAROI_PHYS_LOG_audit-checkpoint_v1.md) is prepared with explicit access and coverage gaps under the author's limited-scope direction. This is readiness for review, not exhaustive literature ingestion or a terrain-production release. The full per-family gap assessment and architecture await author authorization.

The governing request is the author's audit attachment `C:/Users/Zakalwe/.codex/attachments/9fca6b55-df87-4a9d-a5cd-cb04a76a118b/Pasted text.txt`. Its physics and illirium checkpoint remains active. No value below enters a Cëaroi ruling or implementation merely by appearing in this reference.

## Reading map and complete annotation index

The [process literature evidence](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/.claude/worktrees/obligations-registry/ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_REF_process-literature-evidence_v1.md>) contains the full 3-8 sentence annotations, verified bibliographic metadata, equations or algorithm sketches, inspected scale regimes, required inputs, Cëaroi applicability and limitations. The P identifiers below point to its matching numbered entries. Keeping those annotations in one place prevents inconsistent paraphrases and excessive duplication of individual sources; this canonical reference adds a compact equation and parameter register.

**F** means primary full text was accessed and relevant methods/results/limitations inspected. **D** means official documentation or installed source was inspected. **A** means only primary metadata, abstract or indexed excerpts were accessible. An A entry is access debt. F does not certify that all supplementary material, data or code was read or executed. All access dates are 30 November 2026.

| Evidence entry | Verified work or documentation | Access |
|---|---|---|
| P01 | Braun and Willett (2013), *A very efficient O(n), implicit and parallel method to solve the stream power equation governing fluvial incision and landscape evolution*, [DOI](https://doi.org/10.1016/j.geomorph.2012.10.008) | A; algorithm independently documented in P02/P08 |
| P02 | Braun and Deal (2023), *Implicit Algorithm for Threshold Stream Power Incision Model*, [full primary article](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2023JF007140) | F |
| P03 | Whipple and Tucker (1999), *Dynamics of the stream-power river incision model*, [primary reprint](https://sseh.uchicago.edu/doc/Whipple_and_Tucker_1999.pdf) | F |
| P04 | Tucker and Hancock (2010), *Modelling landscape evolution*, [publisher record](https://onlinelibrary.wiley.com/doi/10.1002/esp.1952) | A |
| P05 | Shobe, Tucker and Barnhart (2017), *The SPACE 1.0 model*, [full primary paper](https://gmd.copernicus.org/articles/10/4577/2017/gmd-10-4577-2017.pdf) | F |
| P06 | Yuan and colleagues (2019), *A New Efficient Method to Solve the Stream Power Law Model Taking Into Account Sediment Deposition*, [full primary article](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2018JF004867) | F |
| P07 | Hobley and colleagues (2017), *Creative computing with Landlab*, [primary article](https://esurf.copernicus.org/articles/5/21/2017/esurf-5-21-2017.html) | F |
| P08 | fastscapelib, [official eroder documentation](https://fastscapelib.readthedocs.io/en/latest/api_cpp/eroder.html) | D |
| P09 | Installed Landlab 2.11.0 source and [SpaceLargeScaleEroder user guide](https://landlab.csdms.io/tutorials/landscape_evolution/space/SPACE_large_scale_eroder_user_guide_and_examples.html) | D; exact local paths in P09 |
| P10 | Salles (2016), *Badlands: A parallel basin and landscape dynamics model*, [DOI](https://doi.org/10.1016/j.softx.2016.08.005); Salles and Hardiman (2016), *Badlands: An open-source, flexible and parallel framework to study landscape dynamics*, [DOI](https://doi.org/10.1016/j.cageo.2016.03.011) | F indexed author manuscript for SoftwareX; A for Computers & Geosciences |
| P11 | Salles, Ding and Brocard (2018), *pyBadlands*, [full primary article](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0195557) | F; official process documentation also D |
| P12 | Tarboton (1997), *A new method for the determination of flow directions and upslope areas in grid digital elevation models*, [author full text](https://hydrology.usu.edu/dtarb/dinf.pdf) | F |
| P13 | Barnes, Lehman and Mulla (2014), *Priority-flood*, [author full text](https://richard.science/sci/2014_depressions.pdf) | F |
| P14 | Barnes, Callaghan and Wickert (2021), *Fill-Spill-Merge*, [full primary article](https://esurf.copernicus.org/articles/9/105/2021/index.html) | F |
| P15 | Jain and colleagues (2024), *FastFlow*, [author full text](https://aryamaanjain.github.io/pdf/2024/fastflow.pdf) | F |
| P16 | Roering, Kirchner and Dietrich (1999), *Evidence for nonlinear, diffusive sediment transport on hillslopes*, [author full text](https://seismo.berkeley.edu/~kirchner/reprints/1999_29_Roering_nonlinear.pdf) | F |
| P17 | Heimsath and colleagues (1997), *The soil production function and landscape equilibrium*, [author-uploaded primary text](https://www.researchgate.net/publication/32032413_The_Soil_Production_Function_and_Landscape_Equilibrium) | F, indexed scan with OCR limitations |
| P18 | Landlab ExponentialWeatherer, [official source](https://landlab.csdms.io/_modules/landlab/components/weathering/exponential_weathering.html) | D |
| P19 | Campforts and colleagues (2020), *HyLands 1.0*, [full primary article](https://gmd.copernicus.org/articles/13/3863/2020/gmd-13-3863-2020.html) | F |
| P20 | Hales and Roering (2007), *Climatic controls on frost cracking and implications for the evolution of bedrock landscapes*, [full primary article](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2006JF000616) | F |
| P21 | Hack (1957), *Studies of longitudinal stream profiles in Virginia and Maryland*, [official USGS original](https://pubs.usgs.gov/pp/0294b/report.pdf) | F; bounded CLI retrieval |
| P22 | Horton (1945), *Erosional development of streams and their drainage basins*, [university reprint](https://pdodds.w3.uvm.edu/research/papers/others/1945/horton1945a.pdf) | F; bounded CLI retrieval, OCR limitations |
| P23 | Strahler (1957), *Quantitative analysis of watershed geomorphology*, [university reprint](https://pdodds.w3.uvm.edu/files/papers/others/1957/strahler1957a.pdf) | F; scan/OCR limitations |
| P24 | Strahler (1952), *Hypsometric (area-altitude) analysis of erosional topography*, [primary government reprint record](https://ntrl.ntis.gov/NTRL/dashboard/searchResults/titleDetail/ADA297778.xhtml) | A |
| P25 | Perron, Kirchner and Dietrich (2009), *Formation of evenly spaced ridges and valleys*, [university reprint](https://sseh.uchicago.edu/doc/Perron_et_al_2009.pdf) | F |
| P26 | Rodriguez-Iturbe and colleagues (1992), *Energy dissipation, runoff production, and the three-dimensional structure of river basins*, [primary record](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/91WR03034); related Rinaldo and colleagues (1992), *Minimum energy and fractal structures of drainage networks*, [DOI](https://doi.org/10.1029/92WR00801) | A; related work catalogued |
| P27 | Egholm and colleagues (2009), *Glacial effects limiting mountain height*, [primary reprint](https://glaciers.pdx.edu/fountain/readings/TopicsInGeomorphology/EgholmEtAl2009_GlacialEffectsMountainHeight.pdf) | F; supplementary methods incomplete |
| P28 | Liebl and colleagues (2023), OpenLEM/iSOSIA glacial-model comparison, [full primary article](https://gmd.copernicus.org/articles/16/1315/2023/gmd-16-1315-2023.html) | F |
| P29 | Hoonhout and de Vries (2016), *A process-based model for aeolian sediment transport and spatiotemporal varying sediment availability*, [full primary article](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1002/2015JF003692) | F; official AeoLiS description also D |
| P30 | Ashton, Murray and Arnoult (2001), *Formation of coastline features by large-scale instabilities induced by high-angle waves*, [primary reprint](https://glaciers.pdx.edu/fountain/readings/TopicsInGeomorphology/AshtonEtAl2001_Large-scaleInstabilitiesShoreline.pdf), [name-correction erratum](https://www.nature.com/articles/415666a) | F |
| P31 | Dreybrodt (1996), *Principles of Early Development of Karst Conduits*, [primary abstract](https://agupubs.onlinelibrary.wiley.com/doi/abs/10.1029/96wr01332) | A |
| P32 | Temme and colleagues, *Quantitative Modeling of Landscape Evolution*, [university-hosted primary chapter](https://ris.utwente.nl/ws/portalfiles/portal/276880233/3_s2.0_B9780128182345001401_main.pdf) | F main text; figure screenshots unavailable |
| P33 | *Badlands: Basin & Landscape Dynamics, Documentation & Examples*, historical v1.0, [CSDMS manual](https://csdms.colorado.edu/w/images/Badlands.pdf) | D; complete42-page text and selected figure/equation inspection |

## Equation register

The expressions below are conditional model relations, not universally valid terrain laws. Symbols are local to each row: `z` is surface elevation, `B` bedrock elevation, `H` sediment/soil thickness, `U` uplift, `A` contributing area, `S` dimensionless gradient and `t` time. Material, water and climate states must not be conflated merely because their arrays share a grid.

| Relation | Expression or inspected algorithm | Direct evidence and bound |
|---|---|---|
| Detachment-limited stream power | `dz/dt = U - K A^m S^n` | P02-P03; contributing area/discharge convention matters |
| Uniform steady channel slope | `S = (U/K)^(1/n) A^(-m/n)` | P03; conditional equilibrium, not every reach |
| Implicit numerical update | Downstream-first backward solve; linear `n=1` and nonlinear iteration differ | P02/P08 contain the actual update and accuracy qualifications |
| Distinct substrate and cover | `z=B+H`; bedrock erosion and sediment entrainment/deposition have separate budgets | P05-P06; cover is a cell average |
| Cover shielding | Bedrock exposure factor proportional to `exp(-H/H*)` | P05; does not include all sediment-tool effects |
| Nonlinear hillslope transport | `q_s = -D grad(z)/(1-(abs(grad(z))/S_c)^2)` | P16; mobile-soil regime |
| Soil production parameterization | `P=P0 exp(-H/Hp)` | P18; rate computation differs from coupled transport |
| Finite basin storage | `V(eta)=sum a_i max(eta-z_i,0)` | P14; water volume above bed, not deposited material |
| Aeolian balance | Airborne concentration changes through advection, entrainment and deposition, limited by availability | P29 and its official model description |
| Coastal cell budget | `delta F_i = Q_s,net delta t/(W^2 D_i)` | P30; fractional shoreline cells and assumed active profile depth |
| Valley characteristic length | `Lc=(D/K)^(1/(2m+1))` | P25; that creep/incision model and setting |
| Length-area descriptor | `L=c A^h` | P21; exponent and coefficient are not global constants |
| Drainage density | `Dd=sum(L_channel)/A_basin` | P22-P23; extraction and map scale matter |
| Hypsometric variables | Relative height `h/H` against relative basin area `a/A` | P23-P24; descriptor, not a unique age/process diagnosis |

Glacial ice motion/erosion, deep failure, thermal cracking and dissolution have separate inspected algorithm accounts in P19-P20 and P27-P31. A complete numerical equation is not invented here for a source whose full methods were inaccessible. For framework/version limitations, P08-P09 distinguish documentation from exact installed behavior; none of these sources establishes that a single operator supplies every district's landforms.

## Earth calibration and sensitivity register

No row is an adopted Cëaroi parameter set. Example values are either an inspected Earth field calibration or a clearly stated paper assumption. They remain attached to their source setting and units. The support file's constants table supplies further interpretation without repeating complete source summaries.

| Quantity | Inspected value or basis | Sensitivity and transfer boundary |
|---|---|---|
| `K,m,n` and erosion thresholds | No universal values adopted; effective calibration depends on hydrology, channel geometry and material (P02-P03) | `K` units depend on the area/discharge convention; no unique strength multiplier follows |
| Uplift, base levels, elapsed process time | Model forcing/history, not ordinary material constants (P03/P11) | Similar present heights do not establish a unique history |
| Soil diffusivity and critical gradient | Oregon examples: `D=0.0031-0.0045 m^2/yr`, `S_c=1.20-1.35` (P16) | Site/erosion-rate dependent; not cliff-angle limits |
| Production `P0` and decay depth `Hp` | Supplied coefficients in the official exponential component (P18), no Cëaroi value | Production changes material supply; defaults are not qualification evidence |
| Porosity, settling, erodibility and cover depth | Separate physical/model inputs in P05-P06 | Control storage, shielding and deposition; numerical filling is not their calibration |
| Valley length scale | P25's coefficient ratio, with fixed-`m` algebraic sensitivity `d ln Lc/d ln(D/K)=1/(2m+1)` | No global spacing band adopted |
| Frost temperature/material context | Earth model window -3 to -8 degrees C; ordinary-rock thermal diffusivity approximately 1-2 square mm/s (P20) | Water access and thermal/fracture response remain essential |
| Ice and glacial erosion | P27-P28 provide Earth process/model comparisons, not a universally transferable erosion coefficient | Climate, ice physics, sliding and substrate response are distinct inputs |
| Grain-motion threshold | P11 uses `tau_c=theta_c g d50(rho_s-rho_w)` | Gravity, density contrast, grain size, cohesion and moisture cannot be collapsed into one erodibility value |
| Dissolution and fractures | P31 identifies chemistry, apertures and hydraulic forcing | No soluble illiriac material or dissolution rate is inferred |

The authored peak ceiling, fixed lake stages, marine datum, cargo dimensions and minimum connector width are authored controls, not Earth-calibrated constants. Their exact authority and units belong in the project-context reference and decision registry. This document does not reinterpret them, including any apparent feet/metres or old/current-source conflict.

## Pending author decisions at the physics and illirium intersection

These questions are gathered for the audit checkpoint. Existing rulings must first be located in Phase A; a missing reference is not evidence that the author has never decided.

Historical constants do exist. R24 records erodibility times 0.75 and a
45 degree critical slope as implementation constants under R20, offered
alongside the moderate erosion/numba package. The recovered primary reply
explicitly chooses numba, moderate magnitude and preservation; it does not
repeat those numeric material values. Keep that historical implementation
authority distinct from a universal material law. See the complete R24
exchange in the conversation evidence and
[derivation evidence](CEAROI_PHYS_LOG_historical-derivation-evidence_v1.md).
The new checkpoint concerns physical interpretation and any extension of
those assumptions, not a claim that no material settings were ever used.

1. **Which material responses differ?** Candidate readings include resistance to intact-rock detachment, fracture/failure, conversion to soil, chemical dissolution, and behavior after material has become sediment. Each affects different terms; the literature does not establish one common multiplier.
2. **Mechanical meaning of the fixed ceiling.** The current audit explicitly fixes 27,641 ft, so the number is not a fresh question. Historical gravity and strength derivations must be reconciled before any new mechanical interpretation enters parameters. These erosion references do not establish a common scaling of summit support, detachment, weathering and sediment transport.
3. **Which substrate/history assignments are already fixed?** Soil cover, soluble units, glacial history, frost response and available dune sediment are materially different assumptions. Their local applicability needs existing geology/history rulings or an explicit author reading.
4. **Which hydrology authority applies?** The audit attachment excludes removed hand-drawn rivers, while later conversation rulings require authored yellow systems. The audit must present that conflict and physical implications; this reference chooses neither reading.

## Access debt and evidence custody

Additional review P32, Temme and colleagues, is recorded in the [process-literature annotations](CEAROI_PHYS_REF_process-literature-evidence_v1.md). Its complete main text was read through the university-hosted indexed PDF; figure screenshots failed. It supplements the review corpus and does not close access debt for the separate originals below.

Original full-text debt remains for P01, P04, the Computers & Geosciences P10 original, P24, P26 and P31. P17 and the separate SoftwareX P10 paper were subsequently recovered through indexed author-uploaded primary text. The detailed annotations preserve each access route and its limits; official descriptions do not turn inaccessible originals into full readings.

The bounded documentation round is `F:/LP-terrain/ChatGPT/world_model/evidence/au121`. Its `literature_r1`, `literature_r2` and `literature_r3` outputs retain public PDF/metadata checks, hashes and access logs. Hack and Horton were recovered through that route, with 59 PDF pages and 50 scanned spread-pages respectively. Strahler's government metadata remains available, but the checked official PDF routes failed; an old university copy was absent. The [reader source](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/.claude/worktrees/obligations-registry/ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_LOG_process-paper-reader_v1.py>) and immutable per-job source copies identify what each bounded retrieval did.

No new source code, numerical grid, physical constant, visual output or framework installation is qualified by this reference. Whole-project evidence comparison, architecture candidates, costs, acceptance bands and production scope remain subsequent audit work with their required author checkpoints.
