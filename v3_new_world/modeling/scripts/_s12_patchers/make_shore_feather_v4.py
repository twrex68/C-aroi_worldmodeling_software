"""Patcher (S12): shore feather core v3 -> v4 (+ test v4).
Finding (lake lobe pass trial, LP lake 2 at frac 0.08): the thin-feature hold marked every fine feathered promontory
and bay narrower than 2 R_thin as 'thin' -- 94-96% of the shore within the taper -- so a lobe-scale field could
not move the shore at all. A promontory or a bay cannot change topology when it moves (and the topology gate
catches the rare case that does). v4 holds a thin residual only when it is a NECK (touches the opened body in >= 2
separate places: an isthmus, a strait) or ISOLATED (0 contacts: a small island / pond, kept in shape)."""
from pathlib import Path
S = Path(__file__).resolve().parents[1]
c = (S / "cearoi_shore_feather_v3.py").read_text(encoding="utf-8")
c = c.replace('"""cearoi_shore_feather_v3.py --', '"""cearoi_shore_feather_v4.py -- v3 with NECK-ONLY thin holds: a thin residual (the part of land or water\n'
              'an opening of radius R_thin removes) is held only if it touches the opened body in >= 2 places (an isthmus, a\n'
              'strait) or in none (a small island or pond); promontories and bays (1 contact) move freely (v3 held them all,\n'
              'which froze the shore under a lobe-scale field).\n\ncearoi_shore_feather_v3.py --', 1)
old1 = "    thin_land = land & ~(ndimage.distance_transform_edt(~(dL > r_thin), sampling=(dy, dx)) <= r_thin)\n"
old2 = "    thin_water = water & ~(ndimage.distance_transform_edt(~(dW > r_thin), sampling=(dy, dx)) <= r_thin)\n"
assert c.count(old1) == 1 and c.count(old2) == 1
new = ("    opened_land = ndimage.distance_transform_edt(~(dL > r_thin), sampling=(dy, dx)) <= r_thin\n"
       "    opened_water = ndimage.distance_transform_edt(~(dW > r_thin), sampling=(dy, dx)) <= r_thin\n"
       "    thin_land = _necks(land & ~opened_land, land & opened_land)\n"
       "    thin_water = _necks(water & ~opened_water, water & opened_water)\n"
       "    del opened_land, opened_water\n")
c = c.replace(old1 + old2, new, 1)
helper = '''def _necks(resid, solid):
    """Residual components that are necks (>= 2 separate contacts with the solid body) or isolated (0 contacts)."""
    rl, nr = ndimage.label(resid, S8)
    if nr == 0:
        return np.zeros(resid.shape, bool)
    rd = ndimage.grey_dilation(rl, size=(3, 3))
    contact = solid & (rd > 0)
    cl, nc = ndimage.label(contact, S8)
    n_contacts = np.zeros(nr + 1, np.int64)
    if nc:
        pairs = np.unique(rd[cl > 0].astype(np.int64) * (nc + 1) + cl[cl > 0])
        n_contacts += np.bincount(pairs // (nc + 1), minlength=nr + 1)
    keep = (n_contacts != 1)
    keep[0] = False
    return keep[rl]


def feather(body,'''
c = c.replace("def feather(body,", helper, 1)
(S / "cearoi_shore_feather_v4.py").write_text(c, encoding="utf-8")
t = (S / "test_cearoi_shore_feather_v3.py").read_text(encoding="utf-8")
t = t.replace("cearoi_shore_feather_v3", "cearoi_shore_feather_v4").replace("test_cearoi_shore_feather_v3", "test_cearoi_shore_feather_v4")
(S / "test_cearoi_shore_feather_v4.py").write_text(t, encoding="utf-8")
print("v4 written")
