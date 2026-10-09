# Cëaroi topography audit — 3 October 2026

The strongest recommendation is to **repair the terrain design and acceptance loop before another broad rollout**. The latest complete medium pilots measured here (ET m1/m2) are failed experiments, not accepted baselines. They improve some texture but lose mountain height, retain combed valley structure, and leave major drainage defects. During this audit F124 withdrew the erodibility bands and launched m3; its final surface was not yet present at the late snapshot. The package incorporates that update and directs Claude to inspect m3 before proposing further compute.

The author's two additions are central to this package:

- **Build above, then carve/grade down:** yes, with a spatial erosion budget, protected final crest/floor constraints, and small final grading. The existing pipeline already raises and carves; large overshoot followed by height fitting is part of the present problem.
- **Artistry and organic flexibility:** put editable ridges, valley corridors, confluences, lake basins, quiet areas and focal landforms ahead of procedural detail. Use fractals for subordinate variation, and erosion to elaborate a designed structure. Do not ask uniform noise or a late drainage repair to design the landscape.

Read in this order:

1. [Audit and evidence](AUDIT_REPORT.md): current state, measured changes, causal diagnosis, scope and uncertainties.
2. [Technical and artistic recovery plan](TECHNICAL_RECOVERY_PLAN.md): construction method, equations, editable controls, and bounded experiments.
3. [Reference and software atlas](REFERENCE_AND_SOFTWARE_ATLAS.md): all the requested landscape families, data, methods, standards and primary sources.
4. [Orchestration and acceptance](ORCHESTRATION_AND_ACCEPTANCE.md): task ownership, runbooks, gates, runtime discipline and the authorized order of work.
5. [Claude prompt set](prompts/PROMPT_SET.md): a master handoff followed by five scoped prompts. Start with Prompt 0; the later prompts have explicit prerequisites.
6. [Evidence guide and reproduction](EVIDENCE_GUIDE.md): what was read, measured and rendered, and how to repeat the bounded audit.

The five figures are linked from the reports and documented in [figures/README.md](figures/README.md). Sources, measurements, scripts and prompts are all inside this folder. Large terrain arrays remain in their existing project locations.

**Scope:** topography and its drainage/reference/production dependencies. ArcGIS translation is excluded. No terrain was regenerated or modified; no production scripts or governing root documents were changed. Recommendations are proposals, not new author rulings. This audit freezes evidence at its recorded snapshot; the next Claude session must reconcile any work completed meanwhile.
