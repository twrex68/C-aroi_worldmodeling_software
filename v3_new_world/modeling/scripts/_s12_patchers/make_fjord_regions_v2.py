"""Patcher (S12, R103-1, 2026-09-26): c1_fjord_regions_v1 -> v2.
 R103-1 (ADQ-124 a): LP-3 is fjordland high country -- the R94 fjord upland's southern tail is extended over LP-3's
 provinces at the R94 'ends' level (average 700 m, heights 1,000 m), tapering south beyond them.
 v2 = v1 + --extend <regions file> <region id> [--extend-taper-km 150]:
   core   the named bound region's province CORES, exactly as the locator made them (c1_rough_provinces_v1.recompute:
          the drawn hill + lone stamps closed across 50 km; checked against the ledger km2), on v1's land;
   w      1 on the core, 1 - smoothstep(d / taper) beyond it, d the GEODESIC distance over v1's land
          (c1_rough_regions_v2.geodesic_km at native resolution: never across water or a lake);
   region the id of the fjord region nearest to the core, written only where v1's region is 0 and w > 0 (the
          extension's footprint); v1's region cells are never changed;
   t      the sign of the nearer axis end for the whole extension (the mean along-axis coordinate of the core cells on
          that region's own axis, v1's metric): |t| = 1, so Stage C's R94 profile evaluates at its ends level.
 The npz gains an 'extension' mask (the footprint) only with --extend. Null path: no --extend (= v1 bit-for-bit)."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "c1_fjord_regions_v1.py").read_text(encoding="utf-8")
HEAD = '"""' + NL + 'c1_fjord_regions_v1.py --'
assert p.count(HEAD) == 1
p = p.replace(HEAD, '"""' + NL + 'c1_fjord_regions_v2.py -- v1 + --extend <regions file> <region id> [--extend-taper-km 150] (R103-1): a bound rough-country' + NL
              + 'region\'s province cores join the nearest fjord region as its tail at the R94 ends level (|t| = 1), w = 1 on the cores and' + NL
              + 'a geodesic smoothstep taper over land beyond them; v1\'s region cells unchanged. No --extend = v1 bit-for-bit.' + NL + NL
              + 'c1_fjord_regions_v1.py --', 1)
R = []
L1 = '    ap.add_argument("--axis", choices=("snap", "pca", "ew", "ns"), default="snap")' + NL
R.append((L1, L1
          + '    ap.add_argument("--extend", nargs=2, default=None, metavar=("REGIONS_FILE", "REGION_ID"), help="v2 (R103-1): a bound region (c1_rough_regions --regions file) joining the nearest fjord region as its ends-level tail")' + NL
          + '    ap.add_argument("--extend-taper-km", type=float, default=150.0, help="v2: the extension\'s taper beyond its cores (km)")' + NL))
L2 = "    regs = []" + NL
R.append((L2, L2 + "    axes_ = {}                                                    # v2: each region's axis (for --extend)" + NL))
L3 = "        half = max(hi - cen, cen - lo, 1.0)" + NL
R.append((L3, L3 + "        axes_[rid] = (mu, e1, cen, half)" + NL))
L4 = '    w = np.where(region > 0, smoothstep(dl_ / a.taper_km), 0.0).astype(np.float32)' + NL
BLOCK = r'''    # ---- v2 (R103-1): a bound rough-country region as the ENDS-LEVEL TAIL of the nearest fjord region ----------------
    ext_rep = None; ext_mask = None
    if a.extend:
        import c1_rough_provinces_v1 as RPX
        import c1_rough_regions_v2 as RRX
        ext_file, ext_id = a.extend
        RBX = RRX.load_bindings(ext_file, slug)
        regx = next((r_ for r_ in RBX["regions"] if r_["id"] == ext_id), None)
        if regx is None:
            raise SystemExit(f"REFUSED: region {ext_id} is not bound on {slug} in {ext_file}")
        PVX = RPX.recompute(slug)
        if PVX["partition"] != part:
            raise SystemExit(f"REFUSED: the locator partition {PVX['partition']} is not {part}")
        if PVX["max_rel_err"] > 0.005 or not PVX["same_method"]:
            raise SystemExit(f"REFUSED: the recomputed provinces do not match the ledger (max rel err {PVX['max_rel_err']})")
        labx = [int(PVX["patches"][p_]["label"]) for p_ in regx["provinces"]]
        core_x = PVX["core"] & np.isin(PVX["lab"], labx) & land
        if not core_x.any():
            raise SystemExit(f"REFUSED: {ext_id} has no core on land")
        if not (region > 0).any():
            raise SystemExit("REFUSED: no fjord region to extend")
        del PVX
        ysx, xsx = np.nonzero(core_x)
        # the fjord region the tail joins: the region cell nearest to the core's centroid (km, the mean cell metric)
        cyx, cxx = float(ysx.mean()), float(xsx.mean())
        yr_, xr_ = np.nonzero(region > 0)
        j_ = int(np.argmin(((yr_ - cyx) * dy) ** 2 + ((xr_ - cxx) * dx) ** 2))
        rid_x = int(region[yr_[j_], xr_[j_]]); dist_x = float(np.hypot((yr_[j_] - cyx) * dy, (xr_[j_] - cxx) * dx))
        del yr_, xr_
        # t: the sign of the nearer end, from the core cells' mean along-axis coordinate on that region's own axis
        mu_x, e1_x, cen_x, half_x = axes_[rid_x]
        Yx = ysx * gyy_r[ysx]; Xx = xsx * gxx_r[ysx]
        tx_raw = ((Yx - mu_x[0]) * e1_x[0] + (Xx - mu_x[1]) * e1_x[1] - cen_x) / half_x
        sgn_x = 1.0 if float(tx_raw.mean()) >= 0.0 else -1.0
        # w: 1 on the core, a smoothstep over the geodesic distance over land beyond it
        my_, mx_ = int(np.ceil(a.extend_taper_km / dy)) + 3, int(np.ceil(a.extend_taper_km / dx)) + 3
        ya_, yb_ = max(0, int(ysx.min()) - my_), min(H, int(ysx.max()) + 1 + my_)
        xa_, xb_ = max(0, int(xsx.min()) - mx_), min(W, int(xsx.max()) + 1 + mx_)
        sbx = (slice(ya_, yb_), slice(xa_, xb_))
        dgx, itx = RRX.geodesic_km(core_x[sbx], land[sbx], dy, dx, a.extend_taper_km)
        wx_ = np.where(np.isfinite(dgx), 1.0 - smoothstep(dgx / a.extend_taper_km), 0.0)
        before_ = region[sbx].copy()
        E_ = (wx_ > 0.0) & land[sbx] & (before_ == 0)
        contact = E_ & ndimage.binary_dilation(before_ > 0, np.ones((3, 3), bool))
        sub_r = region[sbx]; sub_t = t_f[sbx]; sub_w = w[sbx]
        sub_r[E_] = rid_x; sub_t[E_] = np.float32(sgn_x); sub_w[E_] = wx_[E_].astype(np.float32)
        ext_mask = np.zeros((H, W), bool); ext_mask[sbx] = E_
        ext_rep = dict(regions_file=str(ext_file), region=ext_id, provinces=regx["provinces"], labels=labx, joins_fjord_region=rid_x,
                       nearest_region_cell_km=round(dist_x, 1), core_px=int(core_x.sum()), core_km2=round(float(core_x.sum() * dy * dx)),
                       footprint_px=int(E_.sum()), footprint_km2=round(float(E_.sum() * dy * dx)), w1_px=int((E_ & (wx_ >= 0.999)).sum()),
                       taper_km=a.extend_taper_km, geodesic_iterations=int(itx), bbox_yyxx=[ya_, yb_, xa_, xb_],
                       t_core_raw=dict(mean=round(float(tx_raw.mean()), 3), min=round(float(tx_raw.min()), 3), max=round(float(tx_raw.max()), 3)),
                       t_set=sgn_x, contact_px_with_existing_region=int(contact.sum()),
                       note="t = the sign of the nearer end (|t| = 1: the R94 ends level); v1's region cells untouched")
        print("v2 extension:", ext_rep, flush=True)
        if contact.any():
            print(f"WARNING v2: the extension touches fjord region {rid_x} on {int(contact.sum())} px (t and w are not blended into v1's cells)", flush=True)
        del core_x, dgx, wx_, before_, E_, contact
'''
R.append((L4, L4 + BLOCK.replace("\r\n", NL)))
L5 = '    np.savez_compressed(out / f"{slug}_fjord_regions.npz", region=region, t=t_f, w=w)' + NL
R.append((L5, '    if ext_mask is None:' + NL
          + '        np.savez_compressed(out / f"{slug}_fjord_regions.npz", region=region, t=t_f, w=w)' + NL
          + '    else:                                                         # v2: the footprint mask only with --extend' + NL
          + '        np.savez_compressed(out / f"{slug}_fjord_regions.npz", region=region, t=t_f, w=w, extension=ext_mask)' + NL))
L6 = '               regions=regs, region_px=int((region > 0).sum()))' + NL
R.append((L6, '               regions=regs, region_px=int((region > 0).sum()))' + NL
          + '    if ext_rep is not None:' + NL
          + '        rep["extension_v2"] = ext_rep; rep["producer_v2"] = "c1_fjord_regions_v2.py (R103-1)"' + NL))
L7 = '    im.save(out / f"{slug}_fjord_regions_plate.png")' + NL
R.append((L7, '    if ext_rep is not None:                                        # v2: the extension outlined' + NL
          + '        ya_, yb_, xa_, xb_ = ext_rep["bbox_yyxx"]' + NL
          + '        d.rectangle([xa_ // f, ya_ // f, xb_ // f, yb_ // f], outline=(220, 0, 220))' + NL
          + '        d.text((xa_ // f + 3, yb_ // f - 14), f"ext {ext_rep[\'region\']} -> R{ext_rep[\'joins_fjord_region\']}, t = {ext_rep[\'t_set\']:+.0f}", fill=(220, 0, 220))' + NL
          + L7))
for o, n in R:
    assert p.count(o) == 1, o[:80]
    p = p.replace(o, n)
out = S / "c1_fjord_regions_v2.py"
assert not out.exists(), "v2 exists: never regenerate a producer in use"
out.write_text(p, encoding="utf-8")
print("wrote", out)
