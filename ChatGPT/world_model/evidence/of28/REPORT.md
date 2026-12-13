# Cleared R13 fjord passages

Both revised openings connect through a continuous submerged bed to exterior ocean. The mouth tiles use 50 m spacing and share every coincident bed and water height with their 250 m shelf tiles. Both registered sills remain 170 m below the 0 m marine surface. [Northern 50 m mouth](F:/LP-terrain/water/fjords/r13-1/revised-mouth-50m.npz) · [Southern 50 m mouth](F:/LP-terrain/water/fjords/r13-2/revised-mouth-50m.npz) · [Author’s revised map](F:/LP-terrain/restart/fjords/r13-shoreline-sources/REVISED.png)

| Verified result | Northern opening | Lower-right opening |
|---|---:|---:|
| Previously dry native centres opened to water | 72 | 95 |
| Native water centres now on a drawn bank | 74 | 124 |
| 50 m centres with a carved bed on the mouth tile | 99,567 | 109,863 |
| 250 m centres with a carved bed on the shelf tile | 6,017 | 6,831 |
| Inner shelf distance seaward of the sill | 22.5 km | 24.0 km |
| Valley floor at the outermost checked section | −192.5 m | −194.0 m |

The prior drawing locates both openings. The new drawing governs their wet boundaries within the marked regions. An eight-native-sample transition returns the shoreline to the existing map at each margin. An independent reader checked the source image interior at 11,966 northern and 18,499 southern shelf-grid positions. All agreed on land or water. The reader also reconstructed the exterior-ocean component from the LP sheet perimeter with both corrected masks applied. It traced a continuous submerged route from native fjord water through each fixed sill to that exterior component. Shoreline precision is limited by the drawing and its geographic registration. [Independent checks](check_r1/out/CHECK.json) · [Saved mask and grid registration](build_r2/out/BUILD.json)

The stored shelf reaches cover the previously tested inner-shelf windows. Their 1 m/km seaward fall, 20 m shoulder relief and gentle inshore grade are construction parameters. The local chart models shoulders across the trough and the prescribed steeper U-shaped bank within 100 m of land. The actual width follows the new water opening where it constrains the carve. Absolute outer-shelf depths beyond these windows remain for the regional marine build. The marine family is B19, a glacial trough continuing into the shelf. Its association with broader shelf morphology is also documented in measured Arctic bathymetry. [Project marine feature atlas](../../../bathymetry_creation_instructions_20260925/REFERENCE_AND_FEATURE_ATLAS.md) · [Arndt et al., northeast Greenland continental shelf](https://doi.org/10.1002/2015GC005931)

The first publish attempt stopped on an invalid output directory before installing any terrain. The retry used the production drainage directory and committed both corrected products. The earlier mouth-control releases retain their historical grids. The current releases identify those earlier products and supply the replacement native mask and georeferenced terrain. [Northern production manifest](F:/LP-terrain/releases/r13-revised-shore-and-trough-1.json) · [Southern production manifest](F:/LP-terrain/releases/r13-revised-shore-and-trough-2.json) · [Original source and registration](F:/LP-terrain/releases/r13-shoreline-source-art.json)
