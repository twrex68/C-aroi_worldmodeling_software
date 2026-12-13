# Scientific and terrain-software design notes

These are source-supported design choices for the shared architecture, not
claims that the new three-family engine is implemented or accepted. Earlier
reading is retained in [fluvial notes](../ph115/READING_FLUVIAL.md) and
[tectonic/glacial notes](../ph115/READING_TECTONIC_GLACIAL.md). The supplied
Sinclair chapter was accessible at abstract level only. The live Britannica
pages and the original NASA Earthdata page were not fully retrievable; the
earlier notes distinguish accessible replacements and excerpts. No complete
reading of unavailable material is claimed.

## Long-time fluvial solves

[Braun and Deal, 2023](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2023JF007140)
develop an implicit, linear-complexity stream-power method with discharge
thresholds and rainfall variability. Its stability advantage makes it a better
basis for sustained incision than globally applying tiny explicit steps.
The routing and other physical fields are still separate calculations, and
first-order spatial treatment can smear sharp features. Architectural inference:
use efficient long-episode solves with current flow and refine changes that
matter, rather than equating a long stable step with an accurate landscape.

[Tzathas et al., 2024](https://www-sop.inria.fr/reves/Basilic/2024/TGSC24/Analytical_Terrains_EG.pdf)
combine analytical stream-power solutions with drainage updates and multigrid
acceleration. This provides a useful route to rapid structural terrain
initialization. Their section 7.4 states that temporal continuity is not
guaranteed, including changes in valley position, and that coupling sediment
deposition and other laws is difficult. Architectural inference: do not replace
the persistent geological history with repeated calls to a terrain-age slider.
Any numerical multilevel work must still solve the actual native 50 m terrain,
not count an upsampled coarse surface as detail.

## Storage, transport and glacial form

The official [Landlab SPACE large-scale guide](https://landlab.csdms.io/tutorials/landscape_evolution/space/SPACE_large_scale_eroder_user_guide_and_examples.html)
separates rock erosion, soil/sediment storage and discharge supplied by routing.
It identifies the large-scale component's explicit update and associated step
restriction. The installed 2.11.0 source was separately inspected and tested in
ph115. Architectural inference: use explicit material and water states, reuse
qualified components, and verify the selected coupling rather than assume
that every component can be combined without changing its semantics.

[Liebl et al., 2023](https://gmd.copernicus.org/articles/16/1315/2023/)
compare OpenLEM glacial erosion with iSOSIA. Broad erosion and valley-width
agreement coexist with different flank geometry and trough cross sections.
The simpler lateral ice-thickness construction and the more detailed model's
steep-slope treatment each introduce limitations. Architectural inference:
regional glacial influence and native valley form need distinct evidence.
Validate walls, floor, shoulders and headwaters together. A matching width or
erosion total cannot certify an F3-quality valley.

## Production tools and wind

World Machine's official [Hurricane Ridge notes](https://help.world-machine.com/topic/build-4046-hurricane-ridge-final/)
describe spatial erosion/soil parameters and feature-size control. Its
[professional tiling documentation](https://help.world-machine.com/topic/world-machine-professional-edition-addendum/)
explains that context-sensitive erosion can differ when a tile cannot see
outside itself. Architectural inference: shared material fields and complete
catchment context are useful production concepts; independent tile erosion
followed by visual blending is inadequate for this project's hydrology.
No World Machine installation or purchase is proposed.

The [AeoLiS model description](https://aeolis.readthedocs.io/en/update_documentation/user/model_description.html)
describes supply-limited wind transport, bed layers and grain fractions, with
moisture and other surface conditions modifying sediment availability.
Architectural inference: wind works on eligible mobile material under the
world's actual forcing. It is not a universal height-texture operation.
This is a formulation reference, not an additional installation request.

## Preserved F3 evidence

The complete F3 source and retained inputs have been recovered, and a fresh
current-gate reconstruction reproduces the approved terrain bit for bit.
Its success comes from the coupled rock body, authored geography and valley
geometry, local material structure, convergence-aware incision and surrounding
support. It is an approved morphological construction, not a proof that all
of its historical approximations describe the complete geological history.
The new architecture preserves that quality floor and uses the scientific
models to repair and generalize its mechanisms by district.
