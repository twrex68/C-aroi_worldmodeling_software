"""Build runner v60: opt-in manifest stage bindings; v59 selections otherwise unchanged.

Specification: ChatGPT/world_model/LP_VERSION_RECONCILIATION_2026-11-08.md (runner v60 /
manifest v2) and LP_ALIGNMENT_REVIEW_2026-11-07.md phase 2. With no --bind flag every
producer selection, guard, dependency contract and print of v59 is preserved; the one
specified unconditional change is the hold wording, which now reads the retained land
spacing from the production manifest instead of carrying a hard-coded 250 m figure.
Every replacement below asserts its exact anchor count, the result must compile, and
the written file keeps v59's CRLF line endings byte for byte outside the edits.
"""
from pathlib import Path

EM = chr(0x2014)  # anchors must match v59's existing bytes; new text never adds one

p = Path(__file__).resolve().parents[1]
old = (p / "c1_s12_medium_chain_v59.py").read_text(encoding="utf-8")
new = old


def swap(anchor, replacement, count=1):
    global new
    assert new.count(anchor) == count, (anchor[:80], new.count(anchor))
    new = new.replace(anchor, replacement)


# 1. Header: v60 description prepended; the v59 history is retained verbatim.
swap('"""c1_s12_medium_chain_v36.py ' + EM + ' verified selective carving review.',
     '"""c1_s12_medium_chain_v60.py - manifest-bound production integration candidates.\n'
     'REUSE CHECK: v59 owns the held chain, review branches and every hold; the pinned\n'
     'production manifest owns candidate identities (LP_VERSION_RECONCILIATION_2026-11-08.md,\n'
     'LP_ALIGNMENT_REVIEW_2026-11-07.md phase 2). With no --bind flag every selection and\n'
     'guard is v59\'s; the hold wording now reads the retained land spacing from the\n'
     'manifest instead of a hard-coded figure. Each swap is opt-in per stage, verified\n'
     'against the manifest\'s pinned candidate identity before any selection is honored,\n'
     'and its window proof is pending: binding changes selection evidence, never\n'
     'qualification, acceptance or launch. See _s12_patchers/make_medium_chain_v60.py.\n'
     '\n'
     'c1_s12_medium_chain_v36.py ' + EM + ' verified selective carving review.')

# 2. Hold wording from the manifest (the one specified unconditional change).
swap('def _require_qualified_earth_workflow():\n'
     '    # ALL terrain types/families: 6–12 varied, qualified Earth examples per\n'
     '    # affected subclass must seed adapted structure and support real pre/post\n'
     '    # comparisons. No exact copies. Preserve 250 m data through downstream/export.\n'
     '    # Audit F1: v43 has no post-comparison producer. Refuse BEFORE scientific work.\n'
     '    # No flag/receipt bypass: a later version must qualify the real lifecycle.\n'
     '    raise SystemExit("EARTH_WORKFLOW_HOLD: post-comparison execution and native "\n'
     '                     "250 m workflow are not qualified; no producer launched")',
     'def _hold_spacing_text():\n'
     '    # v60: the retained land spacing comes from the production manifest\n'
     '    # (land_spacing_m), retiring v59\'s hard-coded 250 m wording. A read\n'
     '    # failure names the manifest rather than guessing a number.\n'
     '    from pathlib import Path as _P\n'
     '    try:\n'
     '        selected = None\n'
     '        argv = sys.argv[1:]\n'
     '        for i, token in enumerate(argv[:-1]):\n'
     '            if token == "--production-bindings":\n'
     '                selected = _P(argv[i + 1])\n'
     '        if selected is None:\n'
     '            selected = (_P(__file__).resolve().parents[3]\n'
     '                        / "ChatGPT/world_model/profiles/lp_production_manifest_v2.json")\n'
     '        spacing = json.loads(selected.read_text(encoding="utf-8"))["land_spacing_m"]\n'
     '        return f"retained {spacing} m"\n'
     '    except Exception:\n'
     '        return "the production manifest\'s retained land-spacing"\n'
     '\n'
     '\n'
     'def _require_qualified_earth_workflow():\n'
     '    # ALL terrain types/families: 6–12 varied, qualified Earth examples per\n'
     '    # affected subclass must seed adapted structure and support real pre/post\n'
     '    # comparisons. No exact copies. Preserve the manifest\'s retained land\n'
     '    # spacing through downstream/export.\n'
     '    # Audit F1: v43 has no post-comparison producer. Refuse BEFORE scientific work.\n'
     '    # No flag/receipt bypass: a later version must qualify the real lifecycle.\n'
     '    raise SystemExit("EARTH_WORKFLOW_HOLD: post-comparison execution and native "\n'
     '                     f"{_hold_spacing_text()} workflow are not qualified; no producer launched")')

# 3. PurePosixPath for candidate-name checks.
swap('from pathlib import Path\n', 'from pathlib import Path, PurePosixPath\n')

# 4. Binding constants, declarations, module state and helpers.
swap('RUN_ENABLED = False  # Stage C input inventory is audit-only; no producer launch or reuse\n',
     'RUN_ENABLED = False  # Stage C input inventory is audit-only; no producer launch or reuse\n'
     '\n'
     '# v60: per-stage production-manifest bindings (LP_VERSION_RECONCILIATION_2026-11-08.md;\n'
     '# alignment review phase 2). Every swap is opt-in: with no --bind flag the selections\n'
     '# below leave v59\'s behavior unchanged. The declarations are recorded statements for\n'
     '# the static extractor, never launch sites; per-swap window proofs remain pending and\n'
     '# belong to the integration allowance, which these bindings do not grant or spend.\n'
     'PRODUCTION_BINDING_STAGES = ("controls", "uplift", "mountain_carve", "fit_floor", "seams",\n'
     '                             "glacial", "plains_fit", "interiors", "drainage",\n'
     '                             "comparison", "gis_export")\n'
     'PRODUCTION_STAGE_DECLARATIONS = {\n'
     '    "controls": "l3_source_support_v26.py",\n'
     '    "uplift": "l3_uplift_field_v35.py",\n'
     '    "mountain_carve": "l3_mountain_lem_v63.py",\n'
     '    "fit_floor": "l3_mountain_lem_v64.py",\n'
     '    "seams": "l3_seam_grade_v15.py",\n'
     '    "glacial": "l3_glacial_v12.py",\n'
     '    "plains_fit": "l3_plains_stage_v126.py",\n'
     '    "interiors": "l3_mountain_interiors_v14.py",\n'
     '    "drainage": "l3_drainage_integrity_v14.py",\n'
     '    "comparison": "c1_dem_anchors_v8.py",\n'
     '    "gis_export": "ChatGPT/gis_conversion_pilot_20261002_v1/run_pilot_v3.py",\n'
     '}\n'
     '_BOUND = frozenset()\n'
     '\n'
     '\n'
     'def _producer_path(raw):\n'
     '    """A producer literal with a \'/\' is repository-relative (the GIS pilot); others live beside this runner."""\n'
     '    return (PV.PROJECT / raw).resolve() if "/" in raw else (HERE / raw).resolve()\n'
     '\n'
     '\n'
     'def _verified_binding_manifest(raw, bound):\n'
     '    """Verify each opted-in stage\'s pinned candidate identity before any selection is honored."""\n'
     '    path = Path(raw) if Path(raw).is_absolute() else (PV.PROJECT / raw)\n'
     '    path = path.resolve()\n'
     '    if not path.is_file() or not path.is_relative_to(PV.PROJECT):\n'
     '        raise SystemExit("HOLD: production bindings manifest missing or outside the project")\n'
     '    doc = json.loads(path.read_text(encoding="utf-8"))\n'
     '    if doc.get("schema") != "terrain-production-readiness-v1" or doc.get("production_authorized") is not False:\n'
     '        raise SystemExit("HOLD: production bindings manifest schema or authorization mismatch")\n'
     '    code = {row["path"]: row["sha256"] for row in doc.get("code", [])}\n'
     '    stages = {row["id"]: row for row in doc.get("stages", [])}\n'
     '    for stage in sorted(bound):\n'
     '        row = stages.get(stage)\n'
     '        declared = PRODUCTION_STAGE_DECLARATIONS.get(stage)\n'
     '        if row is None or declared is None:\n'
     '            raise SystemExit(f"HOLD: {stage} is not a bindable manifest stage")\n'
     '        candidate = row["candidate_path"]\n'
     '        if PurePosixPath(candidate).name != PurePosixPath(declared).name:\n'
     '            raise SystemExit(f"HOLD: {stage} manifest candidate differs from this runner\'s declaration")\n'
     '        target = (PV.PROJECT / candidate).resolve()\n'
     '        if not target.is_file() or code.get(candidate) != PV.sha256(target):\n'
     '            raise SystemExit(f"HOLD: {stage} candidate identity differs from the pinned manifest")\n'
     '    return doc\n')

# 5. New arguments.
swap('    ap.add_argument("--lone-carve-review", default=None, help="pinned carving review and copied checkpoint binding")\n',
     '    ap.add_argument("--lone-carve-review", default=None, help="pinned carving review and copied checkpoint binding")\n'
     '    ap.add_argument("--production-bindings", default=None, help="v60: the pinned production manifest (v2+) that --bind selects from; reading it changes nothing by itself")\n'
     '    ap.add_argument("--bind", action="append", default=[], choices=PRODUCTION_BINDING_STAGES, metavar="STAGE", help="v60: opt in one manifest stage binding; repeatable; no flag = v59 selections")\n'
     '    ap.add_argument("--comparison-task", default=None, help="v60: saved pre/post comparison profile for the bound comparison post-stage")\n'
     '    ap.add_argument("--gis-export-lock", default=None, help="v60: the GIS pilot\'s lock profile for the bound gis_export post-stage")\n')

# 6. Bind set resolution right after parsing.
swap('    a = ap.parse_args()\n'
     '    if a.lone_carve_review and not a.bed_completion_review:',
     '    a = ap.parse_args()\n'
     '    global _BOUND\n'
     '    bound = frozenset(a.bind)\n'
     '    if bound and not a.production_bindings:\n'
     '        raise SystemExit("HOLD: --bind requires --production-bindings (the pinned manifest)")\n'
     '    if a.production_bindings:\n'
     '        _verified_binding_manifest(a.production_bindings, bound)\n'
     '    _BOUND = bound\n'
     '    if a.lone_carve_review and not a.bed_completion_review:')

# 7. Per-stage selections (opt-in; the extractor resolves both options statically).
swap('    A = ARGS[s]; part = A["partition"]; fj = s in FJORD_SHEETS\n',
     '    A = ARGS[s]; part = A["partition"]; fj = s in FJORD_SHEETS\n'
     '    uplift_native_script = "l3_uplift_field_v35.py" if "uplift" in bound else "l3_uplift_field_v34.py"\n'
     '    seam_script = "l3_seam_grade_v15.py" if "seams" in bound else "l3_seam_grade_v7.py"\n'
     '    glacial_script = "l3_glacial_v12.py" if "glacial" in bound else "l3_glacial_v10.py"\n'
     '    plains_script = "l3_plains_stage_v126.py" if "plains_fit" in bound else "l3_plains_stage_v11.py"\n'
     '    interiors_script = "l3_mountain_interiors_v14.py" if "interiors" in bound else "l3_mountain_interiors_v11.py"\n'
     '    integrity_script = "l3_drainage_integrity_v14.py" if "drainage" in bound else "l3_drainage_integrity_v6.py"\n')

# 8. Native Stage C selection and its admission check.
swap('                 ["l3_uplift_field_v34.py", "--slug", s, "--part", part_arg,',
     '                 [uplift_native_script, "--slug", s, "--part", part_arg,')
swap('        native_source = name == "stageC" and cmd[0] == "l3_uplift_field_v34.py"',
     '        native_source = name == "stageC" and cmd[0] == uplift_native_script')

# 9. The carve binding selects the reconciled v63 without the review branch.
swap('    driver_name = ("l3_mountain_lem_v63.py" if a.lone_carve_review else',
     '    driver_name = ("l3_mountain_lem_v63.py" if a.lone_carve_review or "mountain_carve" in bound else')

# 10. fit_floor stage between the carve and the seam; the seam reads its output.
swap('    # 3-7\n'
     '    step("seam", SG, "seam grade v6 + the plateau-core guard and range apron (R121-3, ADQ-137 a)",\n'
     '         ["l3_seam_grade_v7.py", "--slug", s, "--lem", LEM, "--field", FLD] + A["seam"]["args"] +\n'
     '         ["--plateau-core-guard", "0.40", "--range-apron", "0.30", "--out", SG], needs=[LEM, FLD])\n'
     '    step("stageE", GLA, "Stage E v10: S13 receiving-water controls require separate author-approved inputs",\n'
     '         ["l3_glacial_v10.py", "--slug", s, "--field", FLD, "--lem", SG] + A["glacial"]["args"] + ["--out", GLA], needs=[SG, FLD])',
     '    # 3-7\n'
     '    FF = gen("fit_floor")\n'
     '    if "fit_floor" in bound:\n'
     '        step("fit_floor", FF, "approved fit-floor repair of the carve (v64 --repair-fit-floor; the r5 contract is the qualification record)",\n'
     '             ["l3_mountain_lem_v64.py", "--repair-fit-floor", "--slug", s, "--field", FLD, "--lem", LEM,\n'
     '              "--input-heights", f"{LEM}/{s}_lem.npy", "--fit-texture-preserve", "env=10;types=1,2",\n'
     '              "--ftp-guard", "--out", FF], needs=[LEM, FLD])\n'
     '    step("seam", SG, "seam grade v6 + the plateau-core guard and range apron (R121-3, ADQ-137 a)",\n'
     '         [seam_script, "--slug", s, "--lem", LEM, "--field", FLD] + A["seam"]["args"] +\n'
     '         ["--plateau-core-guard", "0.40", "--range-apron", "0.30"] +\n'
     '         (["--input-heights", f"{FF}/{s}_elev_fit_floor.npy"] if "fit_floor" in bound else []) +\n'
     '         ["--out", SG], needs=([LEM, FLD, FF] if "fit_floor" in bound else [LEM, FLD]))\n'
     '    step("stageE", GLA, "Stage E v10: S13 receiving-water controls require separate author-approved inputs",\n'
     '         [glacial_script, "--slug", s, "--field", FLD, "--lem", SG] + A["glacial"]["args"] + ["--out", GLA], needs=[SG, FLD])')

# 11. Plains, integrity and interiors selections.
swap('         ["l3_plains_stage_v11.py", "--slug", s, "--field", FLD, "--lem", SG, "--glacial", GLA] + A["plains"]["args"] +',
     '         [plains_script, "--slug", s, "--field", FLD, "--lem", SG, "--glacial", GLA] + A["plains"]["args"] +')
swap('                                     ["l3_drainage_integrity_v6.py", "--slug", s, "--heights", h, "--partition", part,',
     '                                     [integrity_script, "--slug", s, "--heights", h, "--partition", part,')
swap('         ["l3_mountain_interiors_v11.py", "--slug", s, "--heights", f"{V17}/{s}_elev_v17.npy"] + i_sheet +',
     '         [interiors_script, "--slug", s, "--heights", f"{V17}/{s}_elev_v17.npy"] + i_sheet +')
swap('             ["l3_mountain_interiors_v11.py", "--slug", s, "--heights", src] + i_sheet + INTERIORS_COMMON +',
     '             [interiors_script, "--slug", s, "--heights", src] + i_sheet + INTERIORS_COMMON +')

# 12. The two missing manifest post-stages, bound and explicit-profile only.
swap('    step("sea_cliff_check", SCC, "the 1,100 m sea-cliff gate on the final surface",\n'
     '         ["c1_sea_cliff_check_v2.py", "--slug", s, "--heights", H, "--partition", part, "--out", SCC], needs=[INT])\n'
     '    print(f"== MEDIUM {s} {G} HELD; every stage requires independent science gates")',
     '    step("sea_cliff_check", SCC, "the 1,100 m sea-cliff gate on the final surface",\n'
     '         ["c1_sea_cliff_check_v2.py", "--slug", s, "--heights", H, "--partition", part, "--out", SCC], needs=[INT])\n'
     '    if "comparison" in bound:\n'
     '        if not a.comparison_task:\n'
     '            raise SystemExit("HOLD: the comparison stage needs --comparison-task (saved pre/post profile)")\n'
     '        CMP = gen("dem_anchor_comparison")\n'
     '        step("comparison", CMP, "post-stage DEM anchor comparison (dem anchors v8; evidence, not acceptance)",\n'
     '             ["c1_dem_anchors_v8.py", "--comparison-task", a.comparison_task, "--phase", "after",\n'
     '              "--report", f"{CMP}/comparison_report.json"], needs=[INT])\n'
     '    if "gis_export" in bound:\n'
     '        if not a.gis_export_lock:\n'
     '            raise SystemExit("HOLD: the GIS export stage needs --gis-export-lock (the pilot\'s lock profile)")\n'
     '        GIS = gen("gis_export")\n'
     '        step("gis_export", GIS, "post-stage 25 m GIS export readback (pilot v3; production qualification pending)",\n'
     '             ["ChatGPT/gis_conversion_pilot_20261002_v1/run_pilot_v3.py", "--lock", a.gis_export_lock,\n'
     '              "--out", GIS], needs=[INT])\n'
     '    print(f"== MEDIUM {s} {G} HELD; every stage requires independent science gates")')

# 13. Signature closures for the new stages.
swap('def _signatures(name, slug, part, cmd, needs):',
     'def _fit_floor_signatures(slug, cmd):\n'
     '    """The approved v64 floor repair on the carve surface (the r5 contract pattern)."""\n'
     '    if cmd[0] != "l3_mountain_lem_v64.py" or "--repair-fit-floor" not in cmd or "fit_floor" not in _BOUND:\n'
     '        raise SystemExit("HOLD: fit-floor branch requires the v64 manifest binding")\n'
     '    inputs = _base_input_signatures(cmd)\n'
     '    field = (HERE / _one_flag(cmd, "--field", True)).resolve()\n'
     '    lem = (HERE / _one_flag(cmd, "--lem", True)).resolve()\n'
     '    for p in [(HERE / _one_flag(cmd, "--input-heights", True)).resolve(),\n'
     '              field / f"{slug}_uplift_field.npz", lem / "report.json",\n'
     '              lem / f"{slug}_lem_start.npy", lem / f"{slug}_lem_raw.npy", lem / f"{slug}_lem_domain.npy"]:\n'
     '        if not p.is_file():\n'
     '            raise SystemExit(f"STOPPED: fit-floor input missing {p}")\n'
     '        inputs[PV.rel(p)] = PV.sha256(p)\n'
     '    return inputs, _code_signatures(HERE / cmd[0])\n'
     '\n'
     '\n'
     'def _poststage_signatures(name, cmd):\n'
     '    """Identity closure of the two manifest post-stages; no scientific claim."""\n'
     '    if name not in _BOUND:\n'
     '        raise SystemExit(f"HOLD: {name} runs only under its manifest binding")\n'
     '    producer = _producer_path(cmd[0])\n'
     '    if not producer.is_file():\n'
     '        raise SystemExit(f"HOLD: {name} producer missing: {cmd[0]}")\n'
     '    inputs = _base_input_signatures(cmd)\n'
     '    profile_flag = "--comparison-task" if name == "comparison" else "--lock"\n'
     '    profile = (HERE / _one_flag(cmd, profile_flag, True)).resolve()\n'
     '    if not profile.is_file() or not profile.is_relative_to(PV.PROJECT):\n'
     '        raise SystemExit(f"HOLD: {name} profile missing or outside the project")\n'
     '    inputs[PV.rel(profile)] = PV.sha256(profile)\n'
     '    return inputs, _code_signatures(producer)\n'
     '\n'
     '\n'
     'def _signatures(name, slug, part, cmd, needs):')
swap('    if name == "routingQA":\n'
     '        return _postplains_signatures("routingQA", slug, part, cmd, needs)\n',
     '    if name == "routingQA":\n'
     '        return _postplains_signatures("routingQA", slug, part, cmd, needs)\n'
     '    if name == "fit_floor":\n'
     '        return _fit_floor_signatures(slug, cmd)\n'
     '    if name in ("comparison", "gis_export"):\n'
     '        return _poststage_signatures(name, cmd)\n')

# 14. Guards accept exactly the bound candidate per stage (audit branch otherwise).
swap('    if cmd[0] == "l3_uplift_field_v34.py":\n'
     '        return _stage_c_native_signatures(slug, part, cmd, needs)',
     '    if cmd[0] in ("l3_uplift_field_v34.py", "l3_uplift_field_v35.py"):\n'
     '        return _stage_c_native_signatures(slug, part, cmd, needs)')
swap('    if cmd[0] != "l3_uplift_field_v34.py" or os.environ.get("CEAROI_PROJECT"):\n'
     '        raise SystemExit("HOLD: verified native Stage C branch changed")',
     '    if cmd[0] != ("l3_uplift_field_v35.py" if "uplift" in _BOUND else "l3_uplift_field_v34.py") \\\n'
     '            or os.environ.get("CEAROI_PROJECT"):\n'
     '        raise SystemExit("HOLD: verified native Stage C branch changed")')
swap('    if cmd[0] != "l3_seam_grade_v7.py" or os.environ.get("CEAROI_PROJECT"):',
     '    if cmd[0] != ("l3_seam_grade_v15.py" if "seams" in _BOUND else "l3_seam_grade_v7.py") or os.environ.get("CEAROI_PROJECT"):')
swap('    if len(needs) != 2:\n'
     '        raise SystemExit("HOLD: seam requires verified Stage D and Stage C predecessors")',
     '    if len(needs) != (3 if "fit_floor" in _BOUND else 2):\n'
     '        raise SystemExit("HOLD: seam requires verified Stage D and Stage C predecessors")')
swap('    add(prt / f"{slug}_elev_feathered.npy")\n'
     '    selection = []',
     '    add(prt / f"{slug}_elev_feathered.npy")\n'
     '    if "fit_floor" in _BOUND:\n'
     '        repaired = (HERE / needs[2]).resolve() / f"{slug}_elev_fit_floor.npy"\n'
     '        if (HERE / _one_flag(cmd, "--input-heights", True)).resolve() != repaired:\n'
     '            raise SystemExit("HOLD: seam input heights differ from the fit-floor stage output")\n'
     '        add(repaired)\n'
     '    selection = []')
swap('    if cmd[0] != "l3_glacial_v10.py" or os.environ.get("CEAROI_PROJECT"):\n'
     '        raise SystemExit("HOLD: glacial producer or data-root branch differs from audit")',
     '    if cmd[0] != ("l3_glacial_v12.py" if "glacial" in _BOUND else "l3_glacial_v10.py") or os.environ.get("CEAROI_PROJECT"):\n'
     '        raise SystemExit("HOLD: glacial producer or data-root branch differs from audit")')
swap('    if cmd[0] != "l3_plains_stage_v11.py" or os.environ.get("CEAROI_PROJECT"):\n'
     '        raise SystemExit("HOLD: plains producer or data-root branch differs from audit")',
     '    if cmd[0] != ("l3_plains_stage_v126.py" if "plains_fit" in _BOUND else "l3_plains_stage_v11.py") or os.environ.get("CEAROI_PROJECT"):\n'
     '        raise SystemExit("HOLD: plains producer or data-root branch differs from audit")')
swap('    versions = {"interiors": "l3_mountain_interiors_v11.py",\n'
     '                "integrity": "l3_drainage_integrity_v6.py",\n'
     '                "routingQA": "c1_terrain_routing_qa_v4.py"}',
     '    versions = {"interiors": "l3_mountain_interiors_v14.py" if "interiors" in _BOUND else "l3_mountain_interiors_v11.py",\n'
     '                "integrity": "l3_drainage_integrity_v14.py" if "drainage" in _BOUND else "l3_drainage_integrity_v6.py",\n'
     '                "routingQA": "c1_terrain_routing_qa_v4.py"}')

# 15. Repository-relative producer execution and provenance identity.
swap('        full = ([sys.executable, tracked_name, "--retries", "0", *retained_arg,\n'
     '                 "--authority", AUTH, "--why", f"{why} ({s}, {G})", "--"]\n'
     '                + [str(c) for c in cmd])',
     '        full = ([sys.executable, tracked_name, "--retries", "0", *retained_arg,\n'
     '                 "--authority", AUTH, "--why", f"{why} ({s}, {G})", "--"]\n'
     '                + [str(_producer_path(cmd[0])) if "/" in cmd[0] else cmd[0]]\n'
     '                + [str(c) for c in cmd[1:]])')
swap('            or len(recorded_cmd) != len(cmd) or Path(recorded_cmd[0]).name != cmd[0]',
     '            or len(recorded_cmd) != len(cmd) or Path(recorded_cmd[0]).name != Path(cmd[0]).name')
swap('            or recorded_cmd[1:] != cmd[1:] or producer_hash != PV.sha256(HERE / cmd[0])):',
     '            or recorded_cmd[1:] != cmd[1:] or producer_hash != PV.sha256(_producer_path(cmd[0]))):')

assert new != old
compile(new, "c1_s12_medium_chain_v60.py", "exec")
assert EM not in new[: new.index("c1_s12_medium_chain_v36.py")], "no em dash in new text"
target = p / "c1_s12_medium_chain_v60.py"
assert not target.exists(), target
with target.open("x", encoding="utf-8", newline="\r\n") as stream:
    stream.write(new)
print(target)
