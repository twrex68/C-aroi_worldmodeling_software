# What a seeded canyon generator can borrow from De Carli

[District experiment](CANYON-RESET.md) · [Methods and saved comparison arrays](METHODS.md) · [Previous flow study](FLOW-STUDY.md)

**Keep the district's drainage graph. Test the separation of cliff and footslope as one optional treatment on the surrounding rock.** The strongest evidence in this line of work concerns visual control over stepped terrain. There is a specific reason to distrust the earlier river search, even on its own terms. Its published path score appears to cancel every intermediate height.

## Which source establishes what

The [UFSM acceptance announcement](https://www.ufsm.br/cursos/pos-graduacao/santa-maria/ppgcc/2014/10/02/artigos-aceitos-na-sibgrapi-2014), [Bevilacqua's abstract](https://fernandobevilacqua.com/academic/publications/) and [publisher record](https://doi.org/10.1109/SIBGRAPI.2014.41) identify the 2014 paper by Daniel Michelon de Carli, Cesar T. Pozzer, Fernando Bevilacqua and Victor Schetinger, SIBGRAPI pp. 103–110. The abstract supports noise, mean shift, image processing and graph search. [Galin et al. 2019, §3.2, fig. 11](https://perso.liris.cnrs.fr/eric.galin/Articles/2019-star.pdf#page=7) describe terracing, isolating mesas with passes between valleys, routing a river between controls and smoothing the base. Their summary describes an elevation range objective. It supplies no equation that would resolve the issue below.

The detailed algorithms and measurements below come from **De Carli's 2012 master's dissertation**. The [catalog entry](https://www.grafiati.com/es/literature-selections/algoritmo-de-dijkstra/dissertation/) identifies [UFSM handle 1/5394](https://repositorio.ufsm.br/handle/1/5394). I read the [Portuguese transcription, chapters 3–5](https://livrozilla.com/doc/964640/gera%C3%A7%C3%A3o-procedural-de-cen%C3%A1rios-3d-de-c%C3%A2nions-com-foco-em-...). Some equation symbols and table alignment are lost. Figure references below identify the author's discussion. I could not inspect the original plates through that transcript.

IEEE required browser verification, UFSM and [INPE's archive](https://sibgrapi.sid.inpe.br/) timed out and [OpenAlex](https://api.openalex.org/works/W2091569995) listed only the DOI landing page. No verified 2014 full text or implementation was recovered. The two works share an author and a design, but the 2014 route cost, parameters, implementation changes and evaluation remain unverified.

## Reconstructing the earlier algorithm

1. **Find low ground.** Algorithm 3.3.1 inverts the Perlin image, clusters the result by mean shift, sorts the cluster intensities and selects a threshold by fractional rank. The threshold acts on the inverted input. A fraction of 0.3 picks index 3 among ten intensities. It gives no guarantee that 30 percent of ground area will be plain. Broad and tiny regions can contribute equally to the list.
2. **Connect flats.** In §3.4 and algorithm 3.4.1 connected regions supply centroids. Each is joined to the next in list order by an eight-neighbor search. The route mask changes the working image before the next search. The goal is traversability between game spaces. This makes label order consequential and gives no reason for the connecting paths to respect a divide.
3. **Create steps and set the river.** The route and plain masks affect the surface used to define cliffs. A separately found river is stamped into that result at half the plain intensity (§3.4, fig. 3.7). A single intensity cannot specify a graded longitudinal bed. The dissertation implements the nonrecursive case. Generating the plains from the river appears among future directions in chapter 5.
4. **Separate steep and gentle ground.** A second threshold derived from clustered levels divides high and low relief. The lower contribution is capped at that threshold, offset and Gaussian filtered with a 15 × 15 kernel. The upper excess above the threshold is added back (§3.2, algorithm 3.2.2 and figs. 3.8–3.11). This is a useful way to vary footslope softness without blurring an entire cliff. A literal transfer to 50 m cells would take samples out to 350 m along each axis. The thesis supplies no justification for that physical reach here.

### A route ambiguity that matters even with an identical seed

In §3.4, equations 3.7–3.9 and the accompanying prose describe adding signed height differences along the path. On that reading,

```text
sum over edges (z[next] - z[current]) = z[end] - z[start]
10 → 9 → 8    costs −2
10 → 30 → 8   costs −2
```

Reversing the sign leaves the tie. This is my algebraic check of the transcription. The author acknowledges negative edges in chapter 5 and reports visually interesting paths. Ordinary settled-node Dijkstra assumes nonnegative costs. Here the deeper problem would survive a change of solver. All routes between those endpoints would tie, including ones crossing a ridge. A true maximum-minus-minimum range would distinguish these examples. Neither visual resemblance nor the later survey establishes which score ran in 2014. Preserve the authored river and verify actual receivers after every modification.

## What failed in the author's own tests

| Evidence in the [dissertation](https://livrozilla.com/doc/964640/gera%C3%A7%C3%A3o-procedural-de-cen%C3%A1rios-3d-de-c%C3%A2nions-com-foco-em-...) | Consequence for a district |
|---|---|
| Fig. 4.11 holds seed 93, 16 octaves and radius 6 fixed. Frequencies 0.009, 0.005 and 0.001 produced 50, 20 and 2 centroids. The last looked like stairs. At 0.02 the author reports fragmentation and expensive routing. | Count connected benches and trace how far each extends along the wall. A single width target misses both failures. |
| Figs. 4.12–4.13 report little visual distinction between 8 and 16 octaves, failure at 2, and more plains with fewer cliffs as radius rises. The preferred 4–9 range was subjective. | Treat frequency and clustering as interacting controls. Keep physical wavelength fixed when changing grid size. |
| §§4.3.2–4.3.3 compare views with photos including Canyon de Chelly, Grand Canyon and Santa Elena, then show variation from above. | Evidence for recognizability. No numerical test there of port elevations, feeder capture, catchment continuity or held-out junctions. |
| §4.4, figs. 4.18–4.19 report 22 radii per execution mode on 1024² eight-bit images. Total means were 61 s sequential, 56.44 s with GPU OpenCL and 71.25 s with CPU OpenCL on a Core 2 Duo and Nvidia 320M. Sequential plain clustering, cliff clustering and path connections took 44.29%, 20.47% and 30.32%. | The radius sweep changes the workload. Those are historical timings across unlike maps. Parallelizing one operation gives no portable district throughput estimate. |

The [author-supplied example](https://perso.liris.cnrs.fr/eguerin/demrepo/) logged in [METHODS](METHODS.md) is 1025². The 1024² benchmark above concerns a different work. There is no demonstrated match of seed, crop, padding or vertical scale.

## Backward and forward citation checks

[Crossref's 33 references](https://api.crossref.org/works/10.1109/SIBGRAPI.2014.41) separate several distinct problems. Keys 23 and 27 point to [density-gradient estimation](https://doi.org/10.1109/TIT.1975.1055330) and [mean shift for image analysis](https://doi.org/10.1109/ICCV.1999.790416). Key 29 points to [Chang et al.'s connected-component labeling](https://doi.org/10.1016/j.cviu.2003.09.002). A similar height is a statistical relationship. Connected pixels supply a spatial relationship. Neither imposes a direction of descent. Key 6 leads to [Zhou et al.'s DEM synthesis](https://doi.org/10.1109/TVCG.2007.1027), an alternative for matching branch geometry discussed in [METHODS](METHODS.md). The reference list alone cannot establish how an algorithm was used.

Following the [citing works](https://api.openalex.org/works?filter=cites:W2091569995) leads to two useful checks.

- [Galin et al., fig. 26](https://perso.liris.cnrs.fr/eric.galin/Articles/2019-star.pdf#page=14) show a separate example-based canyon whose local detail hides disconnected drainage. This is not a failure attributed to De Carli. Their [discussion on p. 19](https://perso.liris.cnrs.fr/eric.galin/Articles/2019-star.pdf#page=19) singles out the difficulty of combining a canyon with surrounding plains. Include the plateau and neighboring basins in reviews.
- [Argudo et al. 2025, fig. 21 and pp. 11, 15](https://diglib.eg.org/server/api/core/bitstreams/ad15163c-8e98-494b-abdd-324517936c25/content#page=9) cite De Carli as a specialized generator. They show two-scale topographic position and discuss narrow cuts introduced by depression breaching. Compare classifications before and after drainage repair. A new narrow valley might be a repair scar. [Authors' descriptor code](https://github.com/oargudo/terrain-descriptors) is available for a future comparison.

Two independent studies help delimit the interpretation. [Kusack et al. 2024](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2024JF007808) found that a forced constriction can generate a pool and widening that propagate further sequences downstream. Spontaneous initiation remained uncertain. Repeated narrowing therefore need not identify successive tributaries. These are channel-scale experiments, with no direct transfer of pool dimensions to a 50 m valley grid. [Paris et al. 2019, fig. 15 and table 1](https://people.cs.uct.ac.za/~jgain/wp-content/papercite-data/pdf/paris2019.pdf#page=12) demonstrate overhangs at Zion by augmenting a heightfield with implicit features. Their 1.1 × 1.1 km example addresses the missing third dimension. It cannot validate the drainage of the underlying district.

## A discriminating experiment for seeded districts

Keep one unmodified control for each terrain constructor. Add one variant with only the lower-relief smoothing step. Use identical world coordinates, district seed, graph, strata and fixed heights. Select the threshold once on the complete district and record it with the seed. A crop can change the list of modes even where all shared input pixels are identical. Compare a whole run with overlapping tiles using that same threshold and sufficient filter support. Repeat with tiles processed in reverse order.

Read the saved bed before and after any repair. Reject a changed protected height, changed terminal, diverted feeder, new unintended sink or disagreement on shared samples. For the survivors, compare connected ledge lengths, interruption of ledges at mapped tributaries, wall-to-foot transitions and widths along the approach on unseen bends. Show the full district under both lights without water. If the variant only softens the already fitted mouth, leave it out. These are proposed tests. No generator or terrain trial was run for this appendix.

