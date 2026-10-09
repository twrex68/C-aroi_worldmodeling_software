"""Scratch (agent_I): v3 edits, part B -- the report (placement per stretch, residual causes, seam table), labels."""
from pathlib import Path
p = Path(r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/l3_seam_grade_v3.py")
s = p.read_text(encoding="utf-8")


def rep(a, b, n=1):
    global s
    c = s.count(a)
    assert c == n, (c, a[:80])
    s = s.replace(a, b)


rep('''            noroom_ = S["graded"] & S["room_capped"]
            row["residual_after_by_cause"] = dict(kept_sharp=share(em_ & S["kept"], mi), graded_no_room=share(em_ & noroom_, mi),
                                                   graded_with_room=share(em_ & S["graded"] & ~noroom_, mi),
                                                   not_graded=share(em_ & ~S["graded"] & ~S["kept"], mi))
            row["graded_no_room_share"] = share(noroom_ & mi, mi)''',
    '''            noroom_ = S["graded"] & S["narrowed"]
            g_ = S["graded"] & ~noroom_
            row["residual_after_by_cause"] = dict(kept_sharp=share(em_ & S["kept"], mi), graded_narrowed_no_room=share(em_ & noroom_, mi),
                                                   graded_shifted_room=share(em_ & g_ & (S["case"] == 1), mi),
                                                   graded_shifted_river=share(em_ & g_ & (S["case"] == 2), mi),
                                                   graded_in_place=share(em_ & g_ & (S["case"] == 0), mi),
                                                   not_graded=share(em_ & ~S["graded"] & ~S["kept"], mi))
            row["graded_placement_share"] = dict(in_place=share(S["graded"] & (S["case"] == 0) & mi, mi), shifted_room=share(S["graded"] & (S["case"] == 1) & mi, mi),
                                                 shifted_river=share(S["graded"] & (S["case"] == 2) & mi, mi), narrowed=share(noroom_ & mi, mi))''')

# the stretch table (placement per graded stretch) before the report dict
rep('''    unit_rows.sort(key=lambda r_: -r_["interior_seam_km"] * (r_["extreme_share_before"] or 0))''',
    '''    unit_rows.sort(key=lambda r_: -r_["interior_seam_km"] * (r_["extreme_share_before"] or 0))
    # v3: THE PLACEMENT PER GRADED STRETCH (contiguous graded seam cells of one unit): which case applied, how far it shifted
    stretch_rows = []
    gs_ = np.nonzero(S["graded"])[0]
    CASE_NM = {0: "in place", 1: "shifted: water within reach", 2: "shifted: river along / toward the foot"}
    for u_ in np.unique(S["unit"][gs_]) if gs_.size else []:
        iu = gs_[S["unit"][gs_] == u_]
        y0_, x0_ = int(ys[iu].min()), int(xs[iu].min())
        mk_ = np.zeros((int(ys[iu].max()) - y0_ + 1, int(xs[iu].max()) - x0_ + 1), bool); mk_[ys[iu] - y0_, xs[iu] - x0_] = True
        lab_s, _ = ndimage.label(mk_, np.ones((3, 3), bool))
        ls_ = lab_s[ys[iu] - y0_, xs[iu] - x0_]
        c_ = int(ucls[u_])
        nm_ = gname.get(int(usub[u_])) if c_ in (C_ISLPLAT, C_ISLV17) else (rname.get(int(usub[u_])) if c_ in (C_RPLAT, C_RROUGH) else None)
        for k_ in np.unique(ls_):
            ik = iu[ls_ == k_]
            cs_ = np.bincount(S["case"][ik].astype(np.int64), minlength=3)
            sh_k = (S["a_s"][ik] - TOP_FRAC) * S["w0_s"][ik]
            stretch_rows.append(dict(unit=int(u_), cls=CLASS_NAME[c_], name=nm_, length_km=round(float(S["len"][ik].sum()), 1), cells=int(ik.size),
                                     case=CASE_NM[int(np.argmax(cs_))], cells_in_place=int(cs_[0]), cells_shifted_room=int(cs_[1]), cells_shifted_river=int(cs_[2]),
                                     narrowed_cells=int(S["narrowed"][ik].sum()),
                                     shift_km_p50_max=[round(float(np.nanmedian(sh_k)), 1), round(float(np.nanmax(sh_k)), 1)] if np.isfinite(sh_k).any() else None,
                                     a_over_w_p50=round(float(np.nanmedian(S["a_s"][ik])), 3) if np.isfinite(S["a_s"][ik]).any() else None,
                                     w_km_p50=round(float(np.nanmedian(S["w_s"][ik])), 1) if np.isfinite(S["w_s"][ik]).any() else None,
                                     river_km_p50=round(float(np.median(S["river"][ik])), 1) if np.isfinite(S["river"][ik]).any() else None,
                                     room_km_p50=round(float(np.median(S["room"][ik])), 1) if np.isfinite(S["room"][ik]).any() else None,
                                     extreme_after_share=round(float(S["len"][ik][ext_after[ik]].sum() / max(S["len"][ik].sum(), 1e-9)), 3),
                                     centre_yx=[int(np.median(ys[ik])), int(np.median(xs[ik]))]))
    stretch_rows.sort(key=lambda r_: -r_["length_km"])
    for r_ in place_rows:
        c_ = r_["cls"]
        r_["name"] = gname.get(r_["sub"]) if c_ in (CLASS_NAME[C_ISLPLAT], CLASS_NAME[C_ISLV17]) else (rname.get(r_["sub"]) if c_ in (CLASS_NAME[C_RPLAT], CLASS_NAME[C_RROUGH]) else None)
    gl_ = S["len"][gs_] if gs_.size else np.zeros(0)
    sv_ = (S["a_s"][gs_] - TOP_FRAC) * S["w0_s"][gs_] if gs_.size else np.zeros(0)
    sv_ = sv_[np.isfinite(sv_)]
    vf_ = [sum(r_.get(k_, 0) for r_ in clus_rows) for k_ in ("valleys_filled", "valleys_with_river_kept", "valley_fill_cells")]
    placement = dict(rule="v3: per graded seam cell the ramp stands in place (v2: a = w/3) where its outward reach fits FOOT_ROOM x min(room to water, "
                          "distance to the first river); else it shifts inward by the shortfall (a/w = 1 + fade - FOOT_ROOM x min / ((1 + W_VAR) w), "
                          "at most shift_max), the width (the grade) kept; narrowed only where the water is still within reach at shift_max. A river = an "
                          "input channel draining >= river_km2 that does not flow outward (cos < 0.5: along the foot or toward it) -- the ramp would dam it",
                     river_km2=a.river_km2, river_cos=RIVER_COS, shift_max=a.shift_max, foot_room=a.foot_room,
                     graded_seam_km=round(float(gl_.sum()), 1),
                     km_in_place=round(float(gl_[S["case"][gs_] == 0].sum()), 1) if gs_.size else 0.0,
                     km_shifted_room=round(float(gl_[S["case"][gs_] == 1].sum()), 1) if gs_.size else 0.0,
                     km_shifted_river=round(float(gl_[S["case"][gs_] == 2].sum()), 1) if gs_.size else 0.0,
                     km_narrowed=round(float(gl_[S["narrowed"][gs_]].sum()), 1) if gs_.size else 0.0,
                     shift_km_p50_p90_max=[round(float(np.percentile(sv_, q)), 1) for q in (50, 90)] + [round(float(sv_.max()), 1)] if sv_.size else None,
                     valley_fill=dict(rule=f"a feature-side valley the full ramp would raise >= {VALLEY_MIN_M:g} m above its base-limited target is filled (v1) only when no river (>= river_km2) runs in it or on its rim",
                                      valleys_filled=vf_[0], valleys_with_river_kept=vf_[1], cells_filled=vf_[2]),
                     per_unit=place_rows[:120], stretches=stretch_rows[:400], n_stretches=len(stretch_rows))''')

rep('''               per_class=per_class, measured_not_graded=measured_not_graded,''',
    '''               ramp_placement=placement,
               per_class=per_class, measured_not_graded=measured_not_graded,''')
rep('''ratio_before=S["ratio"].astype(np.float32), ratio_after=ratio_a.astype(np.float32), length_km=S["len"].astype(np.float32))''',
    '''ratio_before=S["ratio"].astype(np.float32), ratio_after=ratio_a.astype(np.float32), length_km=S["len"].astype(np.float32),
                        placement_case=S["case"], narrowed=S["narrowed"], river_km=S["river"].astype(np.float32), a_over_w=S["a_s"].astype(np.float32),
                        shift_km=((S["a_s"] - TOP_FRAC) * S["w0_s"]).astype(np.float32))''')
rep('''"report.json (the Stage D report verbatim + seam_grade_v2 + seam_grade_source_lem)"''', '''"report.json (the Stage D report verbatim + seam_grade_v3 + seam_grade_source_lem)"''')
rep('''    rd["seam_grade_v2"] = rep''', '''    rd["seam_grade_v3"] = rep''')
rep('''{slug} seam grade v2 (R106-2, R106-4; outward ramps, lifted ceilings)''', '''{slug} seam grade v3 (R106-2, R106-4; adaptive ramps: outward, shifted in for water / rivers)''')
rep('''BEFORE | AFTER (seam grade v2) |''', '''BEFORE | AFTER (seam grade v3) |''')
p.write_text(s, encoding="utf-8")
print("ok")
