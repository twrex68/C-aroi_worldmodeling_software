# Original-ink check of three upper fjord arms

The 50 m dry terrain now carries every one of the 61 previously missing centres on the three source-drawn arms. Each has its original branch ID. Following the stored neighbour from each centre reaches confirmed marine water on the corrected wet atlas. These three arms need no further terrain ruling. [Independent numerical readback](witness_r1/out/CHECK.json)

## Original geography

The source comparison uses the marked and pristine LP-F1 and LP-F4 paint plates registered to native geography. It compares the actual coloured pixels, the extracted branch skeleton, and the constructor's smoothed centreline. We use the extractor's original red and orange gap-closing settings to identify the component, then measure ink coverage on the original painted pixels. The first worker used component numbers before gap-closing and stopped. Its corrected rerun retains the image identities and individual sample coordinates. [Source measurements](ink_r2/out/WITNESS.json)

| Source | Prior gap | Where the gap sits on the original course |
| --- | ---: | --- |
| LP-F1 red component 130, branch 9 of trunk 125 | 3 centres | The three lie midway down the 42.64 km arm in one red paint pixel measuring 1,123 × 510 m. The earlier terrain already carried a seven-cell downhill path on this same branch within 249 m. |
| LP-F4 red component 338, branch 1 of trunk 1077 | 51 centres | Thirty-seven precede the first preserved source vertex on the 4.896 km constructed fork join. Fourteen lie within 0.966 km of that vertex along the source. All 51 lie on original red ink, over five painted pixels and within 68 m of its extracted skeleton. |
| LP-F4 orange component 2774, arm o3513 | 7 centres | All seven lie on the 6.187 km constructed join to the receiving fork. Original orange ink begins inland. The closest original orange skeleton is 181–364 m away. |

R135 and R136 give the builder local shaping freedom within each drawn trend. The receiving water, junction depth, drawn topology and backgrading remain binding. Both LP-F4 arms ultimately meet the same modelled fork at +42.081 m. The measured prior terrain on the parent lies at +42.071 m within 34 m of that fork. Modelled heights along a smoothed approach can be fitted jointly to preserve downhill connectivity within the signed grade range. The earlier per-centre predictions were derived elevations. [R135](../../../../AUTHOR_RULINGS_2026-10-05_R135.md) · [R136](../../../../AUTHOR_RULINGS_2026-10-05_R136.md)

## Physical readback

The verifier opens the v6 terrain, confirms its registered file digest, and looks up each of the 61 former gaps by its original global row and column. Every step follows an adjacent centre at a strictly lower measured height. Each last step reaches an independently opened production wet tile at 0 m with a submerged bed.

| Source | Centres recovered on their exact grid seats | Number of downhill steps to marine water | First-step grade in m/km |
| --- | ---: | ---: | ---: |
| LP-F1 red 125, arm 9 | 3 of 3 | 429–431 | 0.33419 |
| LP-F4 red 1077, arm 1 | 51 of 51 | 1,921–1,966 | 0.33418–0.62422 |
| LP-F4 orange o3513 | 7 of 7 | 1,914–1,924 | 0.33417–0.45092 |

These first-step grades lie inside the 5 m per 8–15 km band. The joint reconstruction's 257 remaining candidate centres belong to three generated branches. This forensic round compared existing terrain and wrote evidence alone. [Terrain provider's joint reconstruction](../fd29/joint_r2/out/JOINT.json) · [Independent checks and actual terminal cells](witness_r1/out/CHECK.json)
