# Research check for regional drainage

The question is whether a connected drainage graph is sufficient evidence to construct terrain from its pixel paths. These sources support using basin topology as a guide, subject to separate tests of the terrain and the downstream connections.

| Reference | What to revisit | Implication for this project |
|---|---|---|
| [Cordonnier, Bovy and Braun, 2019](https://esurf.copernicus.org/articles/7/549/2019/) | Sections 2 and 5 distinguish changing flow receivers from changing heights. Basin links cross low passes. | Keep the minimum-pass tests. Validate the independent terrain route all the way to its receiving feature. |
| [Barnes, 2016, Parallel Priority-Flood](https://richard.science/sci/2016_barnes_ppf_published.pdf#page=7) | Section 3.2 and figure 6 combine spill information from multiple tiles before resolving region-wide levels. | Build shared downstream coverage before selecting passes. Transfer the boundary treatment only. Keep P2 closed and preserve the two western paths. |
| [Barnes, Callaghan and Wickert, 2020](https://esurf.copernicus.org/articles/8/431/2020/) | Depression containment, spill connections and geographic links identify different relationships. | Keep separate IDs for a low, its pass, the next receiving channel and the water body. Do not treat an entire pixel chain as one saddle. |
| [Hutchinson, Xu and Stein, 2011](https://www.geomorphometry.org/uploads/pdf/pdf2011/HutchinsonXu2011geomorphometry.pdf#page=3) | Stream elevations and downstream consistency between junctions during terrain interpolation. | Test continuous channel boundaries and shore contacts during elevation construction. Check every adjacent step between mapped samples. |
| [Génevaux et al., 2013](https://perso.liris.cnrs.fr/egalin/Articles/2013-river-networks.pdf) | River hierarchy, watersheds and terrain construction as successive modeling stages. | Use sparse drainage structure to guide relief. The method alone does not certify a sampled height field. |

Prior project sources include reset15/library.json S01, S04, S07, S08 and S43. S04 covers flow accumulation. The separate 2016 Barnes paper above addresses the cross-boundary spill problem. Local checks used divide98/domain.in and wide.in, relief99/audit.in, saddle100/REPORT.txt, basins101/setup.in, experiment.in, hierarchy.in, verify.in, comparison.csv and the stored step arrays.

Search terms for the next review include parallel Priority-Flood global spillover graph, depression hierarchy geolinks, flow routing unchanged elevations, drainage enforcement stream junctions disjunctions, DEM uncertainty watershed boundaries and hydrology based procedural terrain generation. No numerical target or authored ruling is inferred from Earth studies.
