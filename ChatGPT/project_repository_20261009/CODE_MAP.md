# Code and document map

The root README is the entry point. This guide organizes the existing corpus without moving files or breaking path-based provenance.

| Location | Role | Treatment |
|---|---|---|
| Root `AUTHOR_RULINGS_*`, handoffs, audits, manifest and decision queue | Author authority and historical/current state records | Track; resolve later rulings against earlier handoffs |
| `prompts/`, `reference/`, `canon_final/`, `guidelines/`, `layers/` | Track instructions, constants, canon and derivations | Track text; canon changes retain author approval requirements |
| `v3_new_world/modeling/scripts/` | Main production operators, runners, renderers and validators | Track all source versions; higher version is not automatic adoption |
| Script subfolders `_s10_patchers/` through `_s13_carve/` | Version builders, window probes and carve diagnostics | Track source; inspect authority before running any builder |
| `v3_new_world/modeling/registry/` | R73 generation ledger, code hashes, preserved source closure and retention records | Track source and eligible metadata; keep existing registry schemas |
| `v3_new_world/modeling/derivations/`, `archive_plans/` | Scientific basis, design history and superseded plans | Track prose and source |
| `v3_new_world/modeling/intermediates/`, `climate/`, `render/`, `releases/` | Model grids, checkpoints, run outputs and release assets | Ordinary arrays stay external to Git; source/prose remain tracked |
| `modeling/` and `Claude outputs/` | Earlier physical cascade and inherited source | Retain and catalogue; reuse only with the correct inputs and authority |
| `ChatGPT/physical_model/` and other `ChatGPT/` packages | Independent reviews, comparison tools, proposals, proofs and GIS work | Track source/prose/configuration under storage policy; generated data remain local |
| `ChatGPT/world_model/` | Maintained portable contracts, reference catalogues, completion, checkpoint/Windows supervisor and bounded evidence | Reusable modules accept explicit roots/contracts; Cëaroi selection stays in profiles/legacy adapters. Numerical producer/runner migration remains pending; read the current handoff. |
| `Review/` | Author plates, drawings, composed controls and preview evidence | Track selected current controls in LFS and authored line extraction; catalogue other assets |
| `_archive-legacy/`, `backups/`, source snapshots | Historical/reference copies | Preserve; track source/prose; no deletion or bulk relocation |
| `novel/`, `ttrpg/`, `wiki-notes/` | Separate authored tracks | Track text; physical code does not generate culture |
| External Pictures library and cold archives | Map inputs and retained data outside this root | Document existing locations; the repository does not own or back them up |

The [source inventory](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/project_repository_20261009/catalog/code_inventory.csv>) lists every discovered source file outside Git, runtime caches and local environments. It records path, area, bytes, SHA256, a static description, top-level imports and argparse flags. Repeated hashes reveal identical copies without deleting them. A docstring is a description supplied by its author, not evidence of correct execution.

The first scan found about 6,190 source files, including roughly 3,000 provenance code-store files and an installed `.python-packages` runtime. The refreshed catalogue excludes installed runtimes and retains the historical provenance closure. Consequently the file count is **not** a count of independent scientific models. Consult the refreshed [summary](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/project_repository_20261009/catalog/inventory_summary.json>) for exact current counts and [named families](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/project_repository_20261009/catalog/model_families.json>) for related source versions. Hash-addressed code-store files and reference snapshots are excluded from named-model grouping.

Two inherited files failed Python AST parsing in the initial scan: the reference contact-sheet script and one code-store snapshot, listed precisely in the summary. They are preserved as historical source. This is a repository inventory finding, not a claim that every remaining script has been tested.

New model fixes should use a focused branch, preserve the historical producer where required, record the effective authority and parameters, and include saved-output verification. Prefer changes to the established producer/runner interface over creating another competing directory structure. Consolidation of source versions follows a proven integrated pilot.

The [current implementation handoff](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HANDOFF_LAKE_ACCOUNTING.md>) and [run-control guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/RUN_CONTROL.md>) document new module interfaces and exact failures. The maintained package now includes explicit native/polar registration, bounded NPY/NPZ streaming, sparse/receiver/window validation, independently counted small lake area/storage operators and a small discharge-to-volume worker with exact recovery evidence. The [payload guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/PAYLOAD_AND_WATER_VALIDATION.md>) explains production-scale historical checks and remaining closure gaps; the [lake guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/LAKE_ACCOUNTING.md>) documents repaired equations, exact APIs, scientific limits and source comparisons. Full terrain/climate migration remains pending. Original inventory counts describe their recorded scan; they do not automatically include subsequently added maintained code.
