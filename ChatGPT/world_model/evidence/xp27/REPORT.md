# Eight LP terrain rulings and two-way inland cargo traffic

The terrain builder now reads all eight local assignments at their exact native locations. The inland waterway controls carry the Illiriac upstream propulsion benchmark, easy passage for opposing loaded ships up to 80 ft long by 30 ft wide, and the size relationship between the two connector systems. Saral–Carrand is the narrowest connector. The northern waterways linking Wuran, Osul and Carrand must be much wider and deeper. [Author's words](RULING.md) · [Production waterway controls](../../profiles/lp_d111_inland_navigation_v1.json)

## Terrain

| Terrain form | District and block row/column | Native cells |
|---|---|---:|
| Lone mountain | LP-E020 16/25 | 4,944 |
| Lone mountain/hill country | LP-E025 19/58, LP-E025 19/59, LP-E019 43/32 | 5,775 |
| Hill country | LP-E025 19/63, LP-E025 22/53, LP-E023 35/65 | 7,791 |
| Southern Riftlands edge turning to plains | LP-E024 35/55 | 3,081 |

The registry footprints and production bindings independently cover the same 21,591 cells. The 75-cell pocket in 16/25 is included in the lone-mountain ruling. The two pieces of mountain/hill country at 19/58 and 19/59 join along all five of their shared edges. The transition at 35/55 follows all 160 cell edges it shares with the detailed rift floor, with the transition on the plains side. Builders receive mountain/hill country as one combined form. Individual summit positions and elevations require the terrain operator. [Exact lookup footprints](../xr27/lookup_r1/out/PATCH_LOCATORS.json) · [Current block table](current_r1/out/BLOCK_BINDINGS.json)

Thirty-eight native requests through the district entry point recovered the new assignments, the five earlier plain transitions, the detailed fjord and rift outlines, and the four named lake stages and beds. The 3,907-block inventory covers all 105 district instances. Twenty-four of the original 32 steep-plain flags already had more specific terrain. The eight D-111 rulings settle the rest. All 13 real-raster registry tests passed. [Native journal readback](entry_r1/out/ENTRY_CHECK.json) · [Geographic summary](current_r1/out/TERRAIN_SUMMARY.json) · [Registry tests](raster_r1/out/NATIVE_TESTS.json)

## Inland waterways

| Comparable section measure | Saral–Carrand | Osul–Wuran–Carrand |
|---|---:|---:|
| Narrowest sampled bank-to-bank water width | 1.60 km | 6.59 km, at Wuran, among sections reaching both banks |
| Typical bank-to-bank width, weighted by reach length | 3.85 km | 71.55–72.16 km |
| Typical cross-section mean depth, weighted by reach length | 23.12 m | 38.69–38.73 m |
| Narrowest sampled continuous width with at least 5 m of water | 1,274 m | 2,196 m on the native water grid |

The 2,600 Saral–Carrand sections cover 1,717.72 km of the approved main course. The narrowest lies 820.19 km along it. The specific width envelope of 1.60–6.00 km and the existing broad-reach depth controls remain in force. In the north, 840 guide stations sample the inland branches and confluences. Two ways of estimating the local channel direction give the northern ranges above. Both banks were present at 827–828 stations and complete depth data at 742–746. The northern system is deeper on the typical cross-section mean. Some southern reaches have a deeper central channel. The length-weighted median of section maxima is 59.33 m in the south and 47.93–48.20 m in the north. [Width, depth, source identities and coverage](nav_r2/out/NAVIGATION.json)

### Two loaded ships passing

An 80 × 30 ft ship measures 24.384 × 9.144 m. For an engineering check, each hull was given space equal to its full diagonal, about 26.04 m, plus a beam of clearance between the ships and a beam at each bank. This uses a combined width of **79.52 m**. All 2,600 southern sections and 840 northern stations clear this envelope at each trial water depth of 1.5, 3 and 5 m. These are trial water depths for screening. The author's cargo envelope specifies length, beam and loading; it leaves the precise loaded draft open. The actual passage still needs continuous shoal, bend, lake-entrance and current checks at operating flow. The sea-facing falls remain the sole intended barrier. [Two-ship passing results](nav_r2/out/NAVIGATION.json)

### Upstream propulsion

The author approved travel against the current with Illiriac engines equivalent in vessel power-to-weight ratio to the 35 ft cabin cruiser. The manufacturer's hull 3910 listing gives 37.5 kW, while its standard specification on the same page gives 55 kW and approximately 9 metric tonnes nominal displacement. These imply about 4.17 and 6.11 kW/t. The lower value supplies a conservative engineering reference. The manufacturer leaves the displacement loading condition unspecified. Through-water speed and current along the route remain physical modelling inputs. [Manufacturer's specification](https://www.linssenyachts.com/en/latest-news/new-for-sale-grand-sturdy-35-0-ac-3910.html)

The first navigation check measured width and depth against the combined beams of two ships. The final check also used their full lengths, added passing clearance and verified both published reference engine ratings. Both runs are retained. This round used no terrain height attempt or review layout. [First navigation check](nav_r1/out/NAVIGATION.json) · [Current LP production obligations](CARRY_OVER_LP.json) · [Software verification](../xt27/REPORT.md)
