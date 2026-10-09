# Model assets and storage boundaries

The initial metadata scan measured approximately 184 GiB in this project root, excluding Git/runtime caches. It also found seven current authored composition controls totaling approximately 315 MiB. The external Pictures library and any cold archives are additional assets; their volume was not counted in this root scan.

| Storage | Contents | Version/verification behavior |
|---|---|---|
| Ordinary Git | Source across active and historical trees; author rulings, prompts, canon/prose, small configuration and selected registry metadata | Exact file bytes in commits; existing line endings preserved |
| Git LFS | Seven current `control_*-b1_full.json` files and `range rough side descriptions.ods` | Git records content-addressed pointers; actual objects initially live in local `.git/lfs/objects` |
| Managed local assets | Large arrays, checkpoints, previous control bundles, generated plates, grids and reports excluded by policy | Existing provenance/registries plus local path/size inventory; not contained in Git commits |
| External asset locations | Pictures map library and any cold storage referenced by existing ledgers | Remain at their original locations; repository setup neither moves nor backs them up |

The [authored-control manifest](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/project_repository_20261009/catalog/authored_controls.json>) records independently computed SHA256 for the seven JSON controls. LFS protects their version history once committed; these are staged design controls, not accepted generated terrain.

The complete root asset inventory is local and ignored at [asset_inventory.csv](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/project_repository_20261009/.local/asset_inventory.csv>). It records relative paths, bytes and modification times. **Size and time do not establish content integrity.** Large simulation arrays were not reread and hashed during setup. Keep existing PROVENANCE/manifest hashes authoritative where available and validate them before replay or promotion.

The [generation-path catalogue](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/project_repository_20261009/catalog/generation_provenance_paths.csv>) lists provenance files discovered on disk. It does not certify their outputs, count all historical generations, or supersede existing generation registries. A cold-moved or deleted output can still appear in an older registry; inspect the existing cold-move ledgers and archive catalogues to resolve it.

An ordinary clone of this repository will not immediately be able to run the complete project. It also needs the managed assets and original map library. Source metadata and absolute historical paths remain documented so those dependencies can be restored deliberately. Future portability work should introduce a tested path configuration rather than moving all data now.

Local Git is not an off-machine backup. A source `git bundle` does **not** include LFS objects or managed arrays. A complete backup/recovery plan needs the Git history, `.git/lfs/objects`, authoritative inputs, retained generation arrays and their provenance. Store a verified copy on a separate stable device; do not discard sole recovery inputs after a commit. This setup performs no backup, cleanup or bulk data move.

For new runs: use a unique generation ID, save command/inputs/code hashes/seed/parameters/environment, write durable checkpoints, validate readback and final acceptance, then record the source commit and output generation. Commit a small manifest and review result rather than adding every grid to Git.
