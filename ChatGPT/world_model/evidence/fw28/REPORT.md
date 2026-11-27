# Published inland water beds and surfaces

The LP production store now holds the complete 50 m Saral–Carrand section lattice, the five northern fairway strips, all three lake approaches and the five composed turns at lake shores and confluences. Across 76,078 cross-sections and five 21 × 21 turn grids, independent readback checked 10,945,235 stored positions, including 9,330,758 wet samples. These counts include intentional overlap at joins. The signed Saral–Carrand drop is 365.76 m. [Verified production index](F:/LP-terrain/restart/inland/index.json) · [Sealed network release](F:/LP-terrain/releases/inland-water-network-v1.json) · [Independent readback](check_r1/out/CHECK.json)

| Published reach | Length | 50 m sections | Minimum continuous span at 5 m water depth |
|---|---:|---:|---:|
| Saral to Carrand | 1,717.72 km | 34,356 | 1,200 m |
| Wuran to Wuran–Osul confluence | 403.33 km | 8,068 | 5,600 m |
| Osul to Wuran–Osul confluence | 162.86 km | 3,259 | at least 8,000 m |
| Wuran–Osul to Carrand confluence | 80.37 km | 1,609 | at least 8,000 m |
| Carrand to Carrand confluence | 1,031.83 km | 20,638 | at least 8,000 m |
| Carrand confluence to head of sea falls | 401.59 km | 8,033 | at least 8,000 m |
| Wuran, Osul and Carrand shore approaches | 5.59 km together | 115 | 5,100 / 6,650 / 7,150 m |

Every section passes the cargo geometry test for two loaded 80 × 30 ft ships within the provisional 5 m total water depth. The shallowest central track gives 10.38 m in the south and 9.38 m on the northern reaches. The five turning grids preserve a 125 m radius of level water and the earlier shared geographic stage and bed. Every northern main cross-section reaches a lateral edge of its 8 km sampling window. Water beyond those strips still requires the adjoining channel and bank build. The 1,807.94 km connection across Carrand follows 1,275 native lake cells on the signed bed. Seasonal currents, loaded vessel draft, upstream speed and full 50 m lake interiors remain open. [Lake transit available for production](F:/LP-terrain/drainage/inland/carrand-native-transit.json) · [Navigation basis](../nf27/REPORT.md)

## Transfer, restart and readback

Each strip stores its stations and chainage, spherical section coordinates, native LP coordinates, wet mask, lake ownership, water stage and wet bed. Each reach's restart record gives the centre-coordinate transform, planetary radius, signed input hashes, code identities and construction request intervals. The publisher committed each disjoint chunk independently and the final index last, under D-117. Forty-three data releases refer to 62 payload and restart files totalling 211,778,757 bytes before the final index and release manifests. Construction used temporary files inside the supervised local job and removed each staged chunk after publication. [Southern build receipts](south_r1/out/PUBLISHED.json) · [Northern build receipts](north_r1/out/PUBLISHED.json)

The reader reopened every file from the production destination, checked hashes, measured depth and passing widths from the saved samples, and checked every central mesh face across all file seams. The southern reference independently reconstructed the section depths, lake contacts and geographic offsets. The northern reader used independent relative-bed interpolation, signed lake ownership and the common water surface evaluated at each stored geographic position. It compared every northern main section's three central tracks against the previous verified publication and compared all five complete turning grids bit for bit. [Reproduction and verification code](check.py)
