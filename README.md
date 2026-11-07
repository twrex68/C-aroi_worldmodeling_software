# Cëaroi Worldbuilding

Source repository for Cëaroi: authored geography, planetary and landscape models, scientific derivations, review evidence, and the separate setting/novel/game tracks.

Canonical remote: [twrex68/C-aroi_worldmodeling_software](https://github.com/twrex68/C-aroi_worldmodeling_software). All future project development uses this repository, with reviewed staged commits and automated checks on pushes and pull requests. Local history began on 9 October 2026; preserving inherited work does **not** certify its terrain.

The product goal is to convert authored maps into retained 25 m GIS land, then build bathymetry, currents, winds, heat transport, precipitation, hydrology, climate and hazards for a layered 3D globe. Current LP work: [production integration plan](ChatGPT/world_model/LP_PRODUCTION_INTEGRATION_PLAN_2026-11-07.md), [machine-readable manifest](ChatGPT/world_model/profiles/lp_production_manifest_v1.json), and [reusable tests and CI](ChatGPT/world_model/TESTING.md). Scientific readiness remains explicitly gated; green CI is not terrain acceptance.

Start with the [project purpose](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_PROJECT_AND_GOALS.md>) and [project instructions](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AGENTS.md>). For current terrain work, read the [October 9 audit](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_TERRAIN_AUDIT_2026-10-09.md>), [independent execution assessment](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/project_execution_assessment_20261009/ASSESSMENT.md>), [S13 handoff](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_S13_HANDOFF_2026-10-06.md>) and [S13 plan](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_S13_FINAL_TERRAIN_PLAN_2026-10-03.md>). Later author rulings amend historical handoffs; neither a newest filename nor a Git tag is terrain approval.

The author selected Codex as the primary maintainer on 9 October. Preserve the existing authority, provenance, installation approval, data-retention and visual-review requirements. Root historical records remain intact.

| Need | Read |
|---|---|
| Understand the code and directory layout | [Code map](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/project_repository_20261009/CODE_MAP.md>) |
| Find scientific models, stages and their current status | [Model guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/project_repository_20261009/MODELS.md>) |
| Find a script, its hash, imports, flags and description | [Complete source catalogue](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/project_repository_20261009/catalog/code_inventory.csv>) |
| Work with commits, branches and Git LFS | [Version-control guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/project_repository_20261009/VERSION_CONTROL.md>) |
| Locate large data and understand backup boundaries | [Data guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/project_repository_20261009/DATA.md>) |
| Identify the observed interpreter and dependencies | [Environment guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/project_repository_20261009/ENVIRONMENT.md>) |
| Review model weaknesses, reuse options and the update/testing plan | [Model review and plan](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/model_update_review_20261009/REVIEW_AND_PLAN.md>) |
| Continue the implementation and inspect maintained contracts | [World-model foundation](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/README.md>) |
| Resume the current repair milestone | [Carrand pilot handoff](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HANDOFF_CARRAND_PILOT.md>) |
| Review the agreed full-globe finish line and schedule | [Ratified product charter](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/GLOBE_FINISHED_PRODUCT_CHARTER_2026-10-29.md>), [build and review plan](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/GLOBE_BUILD_AND_REVIEW_PLAN_2026-10-29.md>), and [running-record index](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/GLOBE_RUNNING_RECORDS_2026-10-29.md>) — interim date/content follows v62 review |
| Trace the audit to checked code and product state | [Audit crosswalk](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/GLOBE_READINESS_AUDIT_CROSSWALK_2026-10-29.md>) and [validation inventory](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/GLOBE_CODE_AND_PRODUCT_INVENTORY_2026-10-29.md>) |
| Review reusable globe work instructions | [Proposed master prompt](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/prompts/CEAROI_MASTER_PROMPT_globe_PROPOSED_20261029.md>), [working prompt pack](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/prompts/CEAROI_GLOBE_WORKING_PROMPTS_20261029.md>) and five draft skills under `ChatGPT/world_model/skills/` |

Existing paths are preserved because model code, provenance and documents refer to them. New documentation organizes the corpus by purpose and state. Source under historical output and archive trees is included in Git; large arrays, image libraries and scratch data remain managed assets. Seven current authored fjord controls and the author's regional spreadsheet use local Git LFS.

The inherited production chain still needs the integration and acceptance work described in the assessment. Repository setup runs no terrain, ocean, climate or hydrology model and promotes no output to canon.

The original GitHub project description and GNU AGPL v3 license are preserved through the repository-history merge. See [LICENSE](LICENSE).
