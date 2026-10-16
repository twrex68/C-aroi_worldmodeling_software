"""Original-source contract for a conservative lowering eligibility envelope."""
import ast
import copy
import hashlib


def original_upper(source, env):
    tree = ast.parse(source)
    assignments = {n.lineno: n for n in ast.walk(tree) if isinstance(n, ast.Assign)}
    expected = {
        2091: 'UM = dom & (upl > 0)',
        2092: 'upl_tr = UM',
        2194: 'lm = touch[lab_l0] & dom',
        2218: 'lab_h0, n_h0 = ndimage.label(cls == 6, np.ones((3, 3), bool))',
        2221: 'near_h = ndimage.binary_dilation(UM, np.ones((3, 3), bool), 3)',
        2222: 'th_ = np.zeros(n_h0 + 1, bool)',
        2223: 'hm_ = th_[lab_h0] & dom & ~UM',
        2241: 'lm = lm | hm_',
        2276: 'UL = UM | lm',
        2278: 'UL = UM',
        2282: 'upl_tr = UL',
        3794: 'lone_any_ = cls == 5',
        3807: 'cells_ = (upl_tr[s3_] if upl_tr is not None else np.zeros_like(mm_)) & dom[s3_] & ~lone_any_[s3_] & (w_ > 0)',
    }
    # Multiple assignments on line2222 are checked individually, not overwritten.
    for line, text in expected.items():
        matches = [n for n in ast.walk(tree) if isinstance(n, ast.Assign) and n.lineno == line]
        assert any(ast.dump(n, include_attributes=False) == ast.dump(ast.parse(text).body[0], include_attributes=False) for n in matches), (line, text)
    writes = [n for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and n.id == 'upl_tr']
    assert sorted(n.lineno for n in writes) == [2080, 2092, 2282]
    lines = {2091, 2218, 2221, 2222, 2223}
    nodes = sorted([copy.deepcopy(n) for n in ast.walk(tree) if isinstance(n, ast.Assign) and n.lineno in lines], key=lambda n: (n.lineno, n.col_offset))
    assert len(nodes) == 7
    module = ast.Module(body=nodes, type_ignores=[])
    exec(compile(ast.fix_missing_locations(module), '<original maximal-domain hill eligibility>', 'exec'), env)
    # lm consists only of lone footprints and hm_; removing all cls5 eliminates
    # the lone contribution. Using dom=True bounds every actual domain choice.
    upper = (env['UM'] | env['hm_']) & (env['cls'] != 5)
    return upper, dict(original_assignments_sha256=hashlib.sha256(ast.dump(module, include_attributes=True).encode()).hexdigest(),
        all_upl_tr_assignments_checked=True, original_hill_selection_executed=True,
        domain_assumption='All native cells eligible: an upper bound, never a replacement for actual dom/protection/pass exclusions.',
        height_dependent_branches_removed=False, normalized_lowering_noise_still_required=True)
