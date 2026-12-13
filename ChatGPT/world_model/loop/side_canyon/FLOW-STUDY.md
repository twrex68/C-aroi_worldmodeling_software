# Why the smaller arm fades

The previous surface already has a continuously descending route from the smaller arm into the trunk. The broad floor and its banks lose their distinct shapes near the junction in a 10 km view. The older dashboard test credited the ability to infer a connection. The present test asks whether one can follow an eroded floor between two banks into the trunk under both lights.

## Comparing four measured landscapes

The local USGS 3DEP windows in ../canyon_references are 201 by 201 elevations on a 50 m grid. See park-process-reference.png. These are landform comparisons. The elevations in mapped water do not measure submerged channel depth.

| Window | Observation at this scale | Consequence for the carver |
|---|---|---|
| Grand Canyon | Unequal minor ravines taper into larger cuts. Projecting noses and interrupted benches define both sides of the junction. | Model the feeder valley, its intervening spur and its receiving reach together. A continuous line on one bank is insufficient. |
| Dinosaur, Yampa | A tight bend juxtaposes a steep outer wall with a more open inner side. | Allow lateral erosion and deposition to give the two banks different histories. |
| Canyonlands | Large quiet plateau areas terminate at crenulated scarps. The inset drainage occupies only part of the inter-rim width. | Keep the quiet upland. Concentrate subsidiary cuts at rim breaches and model the inner channel separately from the valley width. |
| Bryce | Short, crowded headcuts interrupt a plateau edge. | Use as a comparison for headward dissection and rock projections. Its frost-weathered amphitheatres have a different origin from the target river mouth. |

[NPS Dinosaur geology](https://www.nps.gov/dino/learn/nature/geology.htm) · [NPS Canyonlands geology](https://www.nps.gov/articles/nps-geodiversity-atlas-canyonlands-national-park.htm) · [NPS Bryce geology and weathering](https://www.nps.gov/brca/planyourvisit/faqs.htm) · [USGS on tributary debris fans shaping Grand Canyon junctions](https://pubs.usgs.gov/fs/FS-019-01/)

## External simulations

Glade and colleagues model feedback from cliff-derived blocks on erosion. I inspected the published middle-node channel-cover series in the control and block-enabled 1 m archives. Each has 250,000 samples. The control is zero throughout. The block run has a zero median, a maximum cover fraction of 0.95244 and a final value of 0.21307. The result illustrates intermittent protection of a channel. It does not calibrate block sizes, rates or cover on our 50 m grid. These are published outputs, independent of the local experiment. [Paper](https://repository.library.noaa.gov/view/noaa/26927/noaa_26927_DS1.pdf) · [Versioned archive](https://doi.org/10.6084/m9.figshare.7175267.v2)

| Archive | SHA-256 |
|---|---|
| control_1_meter.zip | c57f99fa5e83a0a072bf2d55de4ed13740a794cca512abbecb91dc422c7a7f0b |
| blocky_1_meter.zip | 16423095fa3ec5b120adca14b869ee73e66abda7ce73e8402493f3ea421d6c73 |

Langston and Tucker give lateral erosion its own rate and link it to flow and channel geometry. That distinction matters here because a vertically eroding model can lower a floor substantially without forming an asymmetric receiving bank. Zhang and colleagues couple abrasion, sediment supply and wall retreat in a bedrock canyon. Their simplified wall geometry limits direct transfer to ledge shape. Neither study establishes that a particular parameter set will reproduce this junction. [Lateral erosion model](https://esurf.copernicus.org/articles/6/1/2018/) · [Rainbow Canyon study](https://www.sedimentology.geo.ttu.edu/wp-content/uploads/2020/08/Zhang-et-al_2020_bedrock-canyons_pnas.pdf)

## Bounded experiment and verdict

Run erode_mouth.py in the project's numerical environment, then render_flow.py in the rendering environment. The input is second-mouth.npz. Twenty-four 2,000-model-year increments use the inherited runoff, erodibility, strata and resistance, reroute on the current surface, apply stream-power incision, release undermined adjacent faces and route the released material. The window receives no inflow from terrain beyond its crop. The calculation represents dry-bed flow routing with simplified sediment transport. It includes neither bend migration nor explicit block armoring. Model time is a sensitivity setting.

6,202 cells changed. Maximum lowering anywhere was 244.44 m. On the original smaller-arm descent, lowering was 89.4 m at row 130, column 112 and 6.3 m at row 105, column 116. The latter is one sample on the old path, and the path shifts laterally. The solid-volume balance passed. The 1,862 protected notch samples, 19,574 opposite-bank samples and three first-bend file hashes passed exact checks.

At 10 km both independent reviewers judged A (trial) and B (previous) tied overall. One found that the two banks fade into a crease in both candidates. The other saw a slightly better defined approach in A but could not identify a stronger junction in either lighting direction. Both identified traceable branching cuts in the reference. The previous pass remains the baseline.

## Next discriminating experiment

Start from the inherited bank before the broad graded opening. Compare vertical erosion alone with vertical erosion plus lateral bank retreat on the same tributary and receiving bend, using identical rock, runoff and simulation time. Let an evolving bed carry sediment through the junction. Preserve the first bend, protected notch and opposite bank. Check longitudinal fall, cross-sections on both sides of the confluence, and volume conservation. At the 10 km scale require independent reviewers to follow the smaller-arm bed and both margins to the receiving channel under each light without a guide line or zoom. If both arms remain smooth where the reference branches, reject that mechanism even if incision is large. If it improves the junction, repeat on a held-out bend before crediting repeatability.

