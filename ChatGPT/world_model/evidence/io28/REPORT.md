# District and island dispatch for the 723 coastal work windows

Every one of the **841,434 native dry cells** in these 723 windows now has a district or a physical island for construction dispatch. The current native terrain class, exact island footprint, range ID, relief region, signed terrain layers and open-ocean contacts travel with each cell. The four transfer files sum to 993,907 bytes. [Original face index](bind_r1/out/INDEX.json) · [Compressed native fields](bind_r1/out/FACES.npz) · [Current contacts and method](resolve_r1/out/CONTACTS.json) · [Compressed current contact assignments](resolve_r1/out/CONTACTS.npz)

| District sourcing on current dry ground | Native cells |
|---|---:|
| Stored component district on the same native pixel | 666,355 |
| Current dry-contact majority also matches the surviving historical district | 15,038 |
| Current dry-contact majority alone | 132 |
| Equal current contacts, resolved by the existing scheduling rule | 107 |
| Physical island with no district assignment | 159,802 |
| Without either district or physical island | **0** |

The island inventory covers 450,148 cells in this group, including 290,346 that also carry a stored district. The specific island type, size, named contracts, terrain substrate and position remain available to its builder. Fifteen windows contain more than one stored district and 298 contain both island and stored district coverage. Native masks locate 14,103 range cells, 9,496 cells in rough-terrain regions, 241,057 cells with authored geology and 56,048 dry cells along open-ocean faces. [Native bind counts](bind_r1/out/CHECK.json)

## The 107 cells in block 8/34

All 107 lie inside the detailed northern fjord country outline. Forty share a face with marine water. Their contiguous dry patch touches LP-E020 and LP-E041 along 38 current dry pixels each. The original district algorithm uses the lowest numeric instance when contact counts tie, so LP-E020 owns the work request. The authored fjord mask supplies the physical terrain throughout the patch. The data carry both fields independently. This resolves the ownership tie without an additional terrain ruling. [Tied cells and physical masks](resolve_r1/out/RESOLUTION.json) · [Original coverage algorithm](../../../../v3_new_world/modeling/scripts/l3_districts_v7_v1.py)

## Reproduction and construction input

The source replay rebuilt all 606 historical uncovered components and reproduced every published assignment using eight-connected dry land and its immediate one-pixel ring. It replayed all 723 native windows and checked the east-west faces of 281 neighboring pairs. The current native classes identify 15,247 plain and 30 margin cells that lacked a stored owner. An exact coordinate table links each of them to historical and current contact evidence. The final pass reopened the transferable controls and checked every dry cell against district and physical island coverage. [Independent replay](read_r2/out/READBACK.json) · [Contact components](read_r2/out/UNRESOLVED.json) · [Native positions](read_r2/out/PENDING_CELLS.npz)

After applying the geographic obligations gate, a builder opens `CoastalDistricts(CoastDispatch(face_index_path), contact_index_path)` and calls `window([y0, x0, y1, x1])` on a native half-open extent. Each JSON index lives beside its companion NPZ. The returned arrays hold the original native fields, effective district and assignment method in matching cells. Outside the 723 windows the geographic fields are zero. Existing district dispatch supplies those other windows. A zero effective district with a positive island ID routes the physical island. The priority order preserves the signed fjord, rift and other bound geology over district background terrain. This round supplies construction inputs and contains no new 50 m heights. [Runtime lookup](../../lp_coastal_dispatch.py) · [Focused regression tests](../../tests/test_lp_coastal_dispatch.py)
