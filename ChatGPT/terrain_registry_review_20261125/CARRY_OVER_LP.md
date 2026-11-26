# LP carry-over inventory, 25 November 2026

The current registry has **110 LP rulings** whose terrain inputs remain outstanding. The 81 entries from the 24 November audit retain their stage assignments. The additions cover four geography controls, 21 individual basins and four individual water surfaces. [One record per ruling](CARRY_OVER_LP.json)

| Proposed stage | Rows |
|---|---:|
| S3 Bindings, boundaries and classes | 5 |
| S3 Bindings, rough-country regions | 16 |
| S4 Drainage routing controls | 29 |
| S5 Lake country operator | 30 |
| S5 Mountain operators, type and front side | 13 |
| S6 Fjord district operator | 9 |
| S6 Marine and final shore | 8 |

## Drainage and lake controls

Fifteen basins have 16 directed legs. L2 first enters L3, which drains west to its closest shore. L6 first enters L7, which drains northeast to its lake. L4 has two separate outlets on opposite sides of its valley divide. P1 goes east into the lake and P4 north into Carrand. P2 stays closed. P3, P5, P8, P10 and P13 carry the Riftlands surface-outlet exemption. The October ledger supplies sources and receivers. The physical corridors and L4 divide require terrain evidence. P7 has a coastal proxy for the bay. [Routing sources and receiver readback](ROUTING_SOURCES.md)

| Lake | Selected surface, m above planet mean sea level |
|---|---:|
| Carrand | 644.5996153878111 |
| Osul | 550.0 |
| Saral | 1044.1856313242267 |
| Wuran | 605.9407663302295 |

The individual lake rows specify level water over the complete named body, within the R23 allowance. The parent selection also governs the surrounding plain means and guide gradient. The inventory records proposed checks and any registry bindings. Terrain conformance requires a saved output assessment. [Approved elevation selection](../world_model/profiles/carrand_middle_elevation_approval_v1.json)

## Reproduction

From the linked worktree, this command compares both saved files byte for byte. Omit `--check` to regenerate them. [Generator](checks/carry_over_lp.py)

```powershell
& '../../../ChatGPT/world_model/.venv/Scripts/python.exe' -B 'ChatGPT/terrain_registry_review_20261125/checks/carry_over_lp.py' --data-root '../../..' --check
```
