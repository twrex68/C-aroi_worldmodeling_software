#!/usr/bin/env python3
"""c1_connectivity_ledger_v3.py -- v2 + the R116-4 fjord mouths (--fjord-mouth: ledger.fjord_mouths and
bathymetry_interface.fjord_mouth_sills, the sill-contract geometry) + a strict per-fjord connectivity
(connected_to_main_ocean_4conn; gate fjords_connected_main_ocean). Null path (no --fjord-mouth): v2's ledger plus the
additive strict keys (Agent N2, 2026-10-01).

c1_connectivity_ledger_v2.py -- the CONNECTIVITY LEDGER v2 and FEATURE RECORDS of the Stage I base stitch: topology
carried as DATA (stitch v1's rule; R12, R15-3, R42-1, R109-1, R114-8) and the interfaces the bathymetry stage joins to
(Agent N, 2026-10-01; PROPOSED for installation in v3_new_world/modeling/scripts/).

    python c1_connectivity_ledger_v2.py --manifest <manifest dir> --stitch65 <world_stitch gen> --out <new dir>
        [--clip-coast <clip_coast gen> ...]

ledger.json:
  lakes          every lake body of every source: lake_uid, name, level (R12: one level; the spread), native area,
                 centroid, SEA CONTACT (must be 0, I5), the SPILL POINT (the lowest land cell of its 8-ring on the final
                 surface: the outlet candidate; L8 stage B confirms the ports)
  fjords         the fjord water bodies (cls 1) per source: area, connected to the ocean (yes / no), mouth cells
                 (fjord cells beside ocean cells): the fjord-to-sea connector records the marine stage joins to
  protected      PASS-MINITH (bed v7's applied passage contract verbatim + its sha256; R42-1), Titha's V-inlet bay
                 (R109-1: sea at native, connected), the Sil crater floors (R40-2), the Riftlands depression (R16-2:
                 land below 0 m, not ocean), Titha's 6,500 m summit (R15-5 / R107-4), the highest ground
  pockets        the 65-km sea pockets the ANY mask closes, with their passage records (R114-8)
  caps           the off-grid north tip and south cap (R114-5, R6-2)
  clip_coasts    the four completed coasts (R114-6): island, departure, area change, source generation
  farhold_foreign  other sheets' land inside the Farhold frame that its 'foreign' mask does not mark (R114-9: recorded)
  bathymetry_interface  what the marine step reads: the master fields (coast flags, f_ocean, water identities, levels),
                 the protected contracts above, and 'provisional river mouths: none in the base stitch -- L8 stage B
                 re-route pending' (the bathymetry instructions' coastal dependency rule)
"""
from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

import cearoi_world_stitch_lib_v1 as L

S8 = np.ones((3, 3), bool)
S4 = ndimage.generate_binary_structure(2, 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--stitch65", required=True)
    ap.add_argument("--clip-coast", action="append", default=[])
    ap.add_argument("--fjord-mouth", action="append", default=[], help="fjord_mouth generation(s) (R116-4)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED (S7-06 guard): {out} exists")
    man = json.loads((Path(a.manifest) / "stitch_input_manifest.json").read_text(encoding="utf-8"))
    srcs = L.load_sources(man)
    s65 = Path(a.stitch65)
    lakes, fjords = {}, {}
    protected = {}
    names = {}
    for s in srcs:
        pj = Path(s.e["partition"]["path"]).with_suffix(".json")
        if pj.exists():
            for b in json.loads(pj.read_text(encoding="utf-8")).get("lake_bodies", []):
                names[(s.slug, int(b["lake_id"]))] = b.get("name")
        z = np.asarray(s.z)
        sea = np.isin(s.cls, (0, 1)) & ~s.land
        sea_adj = ndimage.binary_dilation(sea, S4)
        rows = []
        for k in np.unique(s.lake_id[s.lake_id > 0]):
            m = s.lake_id == k
            yy, xx = np.nonzero(m)
            la, lo, ar = s.geo.forward_cells(yy.astype(np.float64), xx.astype(np.float64))
            ring_all = ndimage.binary_dilation(m, S8) & ~m & s.land & (s.lake_id == 0)
            chan_ring = ring_all & (s.cls == 3)                 # authored channels touching the lake (R12's staircase)
            ring = ring_all & (s.cls != 3)
            if not ring.any():
                ring = ring_all
            ry, rx = np.nonzero(ring)
            j = int(np.argmin(z[ry, rx]))
            sla, slo, _ = s.geo.forward_cells(np.array([float(ry[j])]), np.array([float(rx[j])]))
            v = z[m]
            rows.append(dict(lake_uid=(s.code + 1) * L.LAKE_UID_MULT + int(k), lake_id=int(k), name=names.get((s.slug, int(k))),
                             level_m=float(np.median(v)), level_spread_m=float(v.max() - v.min()), cells=int(m.sum()),
                             km2=float(ar.sum()), centroid=[float(la.mean()), float(lo.mean())],
                             sea_contact_cells=int((m & sea_adj).sum()),
                             authored_channel_cells_on_ring=int(chan_ring.sum()),
                             spill_point=dict(native=[int(ry[j]), int(rx[j])], lat=float(sla[0]), lon=float(slo[0]),
                                              z_m=float(z[ry[j], rx[j]]), above_level_m=float(z[ry[j], rx[j]] - np.median(v)),
                                              note="the lowest non-channel land cell of the lake's 8-ring on the final "
                                                   "surface (the overland spill candidate); authored channels on the ring "
                                                   "are counted separately; L8 stage B confirms the ports")))
        lakes[s.slug] = rows
        fj = (s.cls == 1) & ~s.land
        if fj.any():
            lab, n = ndimage.label(fj, S8)
            oc = (s.cls == 0) & ~s.land
            ol_, _ = ndimage.label(oc, S4)
            osz_ = np.bincount(ol_.ravel())
            osz_[0] = 0
            main_oc = ol_ == int(np.argmax(osz_))
            del ol_
            wl4, _ = ndimage.label(np.isin(s.cls, (0, 1)) & ~s.land, S4)    # the strict test: 4-connected water
            main_w = int(wl4[main_oc][0]) if main_oc.any() else -1
            recs = []
            for k in range(1, n + 1):
                m = lab == k
                mouth = m & ndimage.binary_dilation(oc, S8)
                yy, xx = np.nonzero(m)
                _, _, ar = s.geo.forward_cells(yy.astype(np.float64), xx.astype(np.float64))
                my, mx = np.nonzero(mouth)
                mla, mlo, _ = s.geo.forward_cells(my.astype(np.float64), mx.astype(np.float64)) if my.size else (np.array([]), np.array([]), None)
                recs.append(dict(fjord=int(k), cells=int(m.sum()), km2=float(ar.sum()), connected_to_ocean=bool(mouth.any()),
                                 mouth_cells=int(mouth.sum()),
                                 connected_to_main_ocean_4conn=bool(main_w in set(np.unique(wl4[m]).tolist())),
                                 mouth_centroid=[float(mla.mean()), float(mlo.mean())] if my.size else None))
            recs.sort(key=lambda r: -r["km2"])
            fjords[s.slug] = recs
        if s.slug == "lp":
            pits = (z < -1500) & s.land
            lab, n = ndimage.label(pits, S8)
            cr = []
            for k in range(1, n + 1):
                m = lab == k
                yy, xx = np.nonzero(m)
                j = int(np.argmin(z[yy, xx]))
                la, lo, ar = s.geo.forward_cells(yy.astype(np.float64), xx.astype(np.float64))
                cr.append(dict(floor_m=float(z[yy[j], xx[j]]), lat=float(la[j]), lon=float(lo[j]), km2_below_1500=float(ar.sum())))
            cr.sort(key=lambda r: r["floor_m"])
            yy, xx = np.nonzero(s.land & (z < 0))
            _, _, ar = s.geo.forward_cells(yy.astype(np.float64), xx.astype(np.float64))
            protected["sil_craters"] = dict(authority="R40-2 (canon floors -3,630 / -2,500 / -2,260 / -2,180)", floors=cr)
            protected["riftlands"] = dict(authority="R16-2: an interior depression, NOT ocean", land_below_0_km2=float(ar.sum()))
        if s.slug == "farhold_group":
            k = int(np.argmax(np.where(s.land, z, -1e9)))
            y, x = np.unravel_index(k, z.shape)
            la, lo, _ = s.geo.forward_cells(np.array([float(y)]), np.array([float(x)]))
            seaf = (s.cls == 0) & ~s.foreign
            lab, n = ndimage.label(seaf, S4)
            by, bx = s.geo.inverse(np.array([-3.02]), np.array([13.53]))
            sizes = ndimage.sum(np.ones_like(lab), lab, np.arange(n + 1))
            bl = int(lab[int(round(by[0])), int(round(bx[0]))])
            protected["titha_summit"] = dict(authority="R15-5 / R107-4", z_m=float(z[y, x]), lat=float(la[0]), lon=float(lo[0]),
                                             native=[int(y), int(x)])
            protected["titha_v_inlet_bay"] = dict(authority="R109-1: a bay with a narrow inlet", point=[-3.02, 13.53],
                                                  sea_at_native=bool(bl > 0),
                                                  connected_to_main_sea=bool(bl == int(np.argmax(sizes[1:]) + 1)))
            # other sheets' land inside the group frame not marked foreign
            gap = {}
            for t in srcs:
                if t.slug == "farhold_group":
                    continue
                Hn, Wn = t.geo.frame_shape
                gy_, gx_ = np.meshgrid(np.arange(0, Hn, 64.0), np.arange(0, Wn, 64.0), indexing="ij")
                pla, plo = t.geo.latlon(gy_.ravel(), gx_.ravel())
                py_, px_ = s.geo.inverse(pla, plo)
                if not s.geo.inside(py_, px_, 128.0).any():      # a cheap prefilter: the sheet's frame misses the group frame
                    continue
                yy, xx = np.nonzero(t.land)
                la_, lo_, ar_ = t.geo.forward_cells(yy.astype(np.float64), xx.astype(np.float64))
                fy, fx = s.geo.inverse(la_, lo_)
                ins = s.geo.inside(fy, fx, 0.5)
                if not ins.any():
                    continue
                iy = np.clip(np.rint(fy[ins]).astype(int), 0, s.foreign.shape[0] - 1)
                ix = np.clip(np.rint(fx[ins]).astype(int), 0, s.foreign.shape[1] - 1)
                marked = s.foreign[iy, ix]
                gap[t.slug] = dict(land_in_frame_km2=float(ar_[ins].sum()), not_marked_foreign_km2=float(ar_[ins][~marked].sum()))
            protected["farhold_foreign_gap"] = dict(authority="R114-9: recorded", per_sheet=gap,
                                                    effect="none on the stitch (rule 1: a source's sea never deletes another "
                                                           "source's land); the group's own L8 / sea floor treat those cells as sea")
    bed = Path(man["structural_bed_reference"]["path"])
    pc = bed / "passage_contracts_applied.json"
    protected["minith"] = dict(authority="R15-3, R42-1", contract=json.loads(pc.read_text(encoding="utf-8")),
                               sha256=L.sha256(pc), rule="the marine stage consumes THIS contract, not the raster cells")
    rel = json.loads((s65 / "relief_set.json").read_text(encoding="utf-8"))
    protected["highest_ground"] = rel["highest_ground"]
    clip = []
    for cdir in a.clip_coast:
        r = json.loads((Path(cdir) / "report.json").read_text(encoding="utf-8"))
        for i in r["islands"]:
            clip.append(dict(generation=Path(cdir).name, slug=r["slug"], gazetteer_id=i["gazetteer_id"], name=i.get("name"),
                             edge=i["edge"], cut_km=i["L_km"], departure_max_km=i["departure_max_km"],
                             departure_mean_km=i["departure_mean_km"], area_before_km2=i["area_before_km2"],
                             area_after_km2=i["area_after_km2"], area_change_pct=i["area_change_pct"]))
    mouths = []
    for mdir in a.fjord_mouth:
        r = json.loads((Path(mdir) / "report.json").read_text(encoding="utf-8"))
        for m_ in r["mouths"]:
            th = m_["threshold"]
            mouths.append(dict(generation=Path(mdir).name, slug=r["slug"], id=m_["id"], authority="R116-4 (ADQ-181 a)",
                               width_km=m_["width_km"], width_status=m_.get("width_status"),
                               fjord_body_km2=m_["fjord_body_km2"], length_through_land_km=m_["length_through_land_km"],
                               bearing_fjord_to_sea_deg=m_["bearing_fjord_to_sea_deg"], centreline_latlon=m_["centreline_latlon"],
                               threshold=dict(crest_latlon=th["crest_latlon"], crest_former_land_m=th["crest_former_land_m"],
                                              realized_width_km=th["realized_width_km"],
                                              cells=[dict(lat=c["lat"], lon=c["lon"], former_land_m=c["former_land_m"]) for c in th["cells"]]),
                               fjord_point=m_["fjord_point"], sea_point=m_["sea_point"], channel_cells=m_["channel_cells"],
                               sill_contract_note=m_["sill_contract_note"]))
    led = dict(producer=Path(__file__).name, date=str(date.today()), manifest=Path(a.manifest).name, stitch65=s65.name,
               rule="lake / marine topology carried as DATA: every lake keeps one level (R12), sealed except at its ports; "
                    "connections below a grid's resolution arrive as records, never by dilating raster cells",
               lakes=lakes, lake_count=sum(len(v) for v in lakes.values()),
               lakes_with_sea_contact=[[s, r["lake_id"]] for s, v in lakes.items() for r in v if r["sea_contact_cells"]],
               max_level_spread_m=max([r["level_spread_m"] for v in lakes.values() for r in v] or [0.0]),
               fjords=fjords, protected=protected,
               pockets=json.loads((s65 / "pockets.json").read_text(encoding="utf-8")),
               caps=json.loads((s65 / "caps.json").read_text(encoding="utf-8")), clip_coasts=clip,
               bathymetry_interface=dict(
                   master_fields=["f_ocean", "coast", "water_class", "lake_uid", "water_level", "z_dry", "zmax", "owner", "valid"],
                   coastline="the f_ocean = 0.5 contour of the master tiles; coast bits 2 / 4 mark the pixels either side; "
                             "mixed pixels carry their exact fractions",
                   structural_parent=man["structural_bed_reference"],
                   provisional_river_mouths="none in the base stitch: the L8 stage B re-route on these surfaces is pending; the "
                                            "marine step must not cement mouths (bathymetry instructions: moving mouths)",
                   fjord_connectors="the 'fjords' records above (mouth centroids, connectivity)",
                   protected_contracts=["minith", "titha_v_inlet_bay", "sil_craters", "riftlands"]))
    gates = dict(lakes_one_level=led["max_level_spread_m"] <= 1e-3, lakes_no_sea_contact=not led["lakes_with_sea_contact"],
                 titha_6500=protected.get("titha_summit", {}).get("z_m") == 6500.0,
                 titha_bay_open=bool(protected.get("titha_v_inlet_bay", {}).get("connected_to_main_sea")),
                 fjords_connected=all(r["connected_to_ocean"] for v in fjords.values() for r in v),
                 fjords_connected_main_ocean=all(r["connected_to_main_ocean_4conn"] for v in fjords.values() for r in v))
    if mouths:
        led["fjord_mouths"] = mouths
        led["bathymetry_interface"]["fjord_mouth_sills"] = dict(
            rule="R116-4: the bathymetry stage gives each mouth a submerged sill (Worker B1 designs the contract); the "
                 "threshold cells mark the former land sill crest across the channel; the channel is fjord water at 0 m "
                 "in the base stitch (no bed)", mouths=[m_["id"] for m_ in mouths])
        led["bathymetry_interface"]["protected_contracts"] = led["bathymetry_interface"]["protected_contracts"] + ["lp_fjord_mouth_sills"]
    led["open_issues"] = ([dict(issue="R13's two LP fjords (opened to the ocean by the override) are ENCLOSED by land in every "
                                      "partition since v3: a 2-3 cell (4.6-6.7 km) strip, the old R12 sill, separates each from "
                                      "the sea; recorded, not fixed (a terrain / marine decision)",
                                fjords=[dict(km2=r["km2"], mouth_cells=r["mouth_cells"]) for r in fjords.get("lp", [])])]
                          if fjords.get("lp") and not all(r["connected_to_ocean"] for r in fjords["lp"]) else [])
    led["gates"] = gates
    out.mkdir(parents=True)
    (out / "ledger.json").write_text(json.dumps(led, indent=1, default=float), encoding="utf-8")
    print(f"LEDGER_OK {out.name}: {led['lake_count']} lakes, fjords {sum(len(v) for v in fjords.values())}, gates {gates}")


if __name__ == "__main__":
    main()
