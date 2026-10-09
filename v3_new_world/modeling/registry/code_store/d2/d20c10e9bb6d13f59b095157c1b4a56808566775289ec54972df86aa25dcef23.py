"""agent C: write the v2 (any-sheet) copies of the window measure scripts from the ET-only originals (kept as records)."""
from pathlib import Path

AC = Path(__file__).resolve().parent


def patch(src, dst, reps):
    t = (AC / src).read_text(encoding="utf-8")
    for o, n in reps:
        assert t.count(o) == 1, (src, o[:70])
        t = t.replace(o, n)
    assert not (AC / dst).exists(), dst
    (AC / dst).write_text(t, encoding="utf-8")
    print("wrote", dst)


patch("measure_window.py", "measure_window_v2.py", [
    ('"""agent C (S12, 2026-09-26): measure and plate the Stage C v16 region proof against the v15 reference on one window.\n',
     '"""agent C (S12, 2026-09-26), v2 of measure_window.py: any sheet (--slug, --part, --ref-label, --kmpx); JSON keys keep the\n'
     'names "v15" (= the reference field\'s run) and "v16". Measure and plate the Stage C v16 region proof on one window.\n'),
    ('PART = "partition_20260925_v17e_ela_tarem"\n', 'PART = "partition_20260925_v17e_ela_tarem"\nREF = "v15"\n'),
    ('    ap.add_argument("--tag", required=True)\n',
     '    ap.add_argument("--tag", required=True)\n'
     '    ap.add_argument("--slug", default="ela_tarem"); ap.add_argument("--part", default="partition_20260925_v17e_ela_tarem"); ap.add_argument("--ref-label", default="v15")\n'
     '    ap.add_argument("--kmpx", type=float, default=1.6)\n'),
    ('    a = ap.parse_args()\n', '    a = ap.parse_args()\n    global slug, PART, REF, KMPX\n    slug, PART, REF, KMPX = a.slug, a.part, a.ref_label, a.kmpx\n'),
    ('    rep = dict(window=[y0, x0, h, w], ', '    rep = dict(slug=slug, reference_label=REF, window=[y0, x0, h, w], '),
    ('              ("uplands: v15 only blue, v16 only orange, both purple; lones brown", to_phys_rgb(urgb)),\n              ("v15 target peak rise (upl_peak - record), 0..2500 m", to_phys_rgb(t15rgb)),\n',
     '              (f"uplands: {REF} only blue, v16 only orange, both purple; lones brown", to_phys_rgb(urgb)),\n              (f"{REF} target peak rise (upl_peak - record), 0..2500 m", to_phys_rgb(t15rgb)),\n'),
    ('f"{slug} window {y0},{x0} {h}x{w} (native), physical {KMPX} km/px: Stage C v15 vs v16 ({a.region} and neighbours)"',
     'f"{slug} window {y0},{x0} {h}x{w} (native), physical {KMPX} km/px: Stage C {REF} vs v16 ({a.region} and neighbours)"'),
    ('    save_panels([("v15 pre-carve raise (driver start - record), 0..2500 m",', '    save_panels([(f"{REF} pre-carve raise (driver start - record), 0..2500 m",'),
    ('"the pre-carve raise of the transient uplands (driver v18 lem_start - record): v15 | v16"', 'f"the pre-carve raise of the transient uplands (driver v18 lem_start - record): {REF} | v16"'),
    ('    save_panels([("v15 field -> driver v18 (carved, final)",', '    save_panels([(f"{REF} field -> driver v18 (carved, final)",'),
    ('f"carved result, same window, same driver v18 arguments (chain P3 + --workers 2 --window): v15 | v16"',
     'f"carved result, same window, same driver v18 arguments (chain P3 / Q4 Stage D + --workers 2 --window): {REF} | v16"'),
    ('"cross-sections: record grey, v15 final blue, v16 pre-carve start orange, v16 final red, v16 target peak dotted red; membership green (right axis 0..1)"',
     'f"cross-sections: record grey, {REF} final blue, v16 pre-carve start orange, v16 final red, v16 target peak dotted red; membership green (right axis 0..1)"'),
])

patch("overlap_pairs.py", "overlap_pairs_v2.py", [
    ('    python overlap_pairs.py <v16 field dir> <v16 lem dir> <region> <out.json>\n"""',
     '    python overlap_pairs_v2.py <v16 field dir> <v16 lem dir> <region> <out.json> <slug> <part> <ref field dir> <y0> <x0> <h> <w>\n(v2: any sheet and window; the all-sheet bindings)\n"""'),
    ('from measure_window import RF, SC, PART, slug, LC_REACH_KM, unit_noise_full  # noqa: E402\n',
     'import measure_window as MW  # noqa: E402\nfrom measure_window import RF, SC, LC_REACH_KM  # noqa: E402\n'),
    ('fdir, ldir, region, outp = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4])\ny0, x0, h, w = 2700, 2950, 500, 650\n',
     'fdir, ldir, region, outp = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4])\nslug, PART, REFD = sys.argv[5], sys.argv[6], Path(sys.argv[7])\n'
     'y0, x0, h, w = (int(v) for v in sys.argv[8:12])\nMW.slug = slug\nunit_noise_full = MW.unit_noise_full\n'),
    ('F16 = np.load(fdir / f"{slug}_uplift_field.npz"); F15 = np.load(RF / "uplift_field_20260926_v4_ela_tarem" / f"{slug}_uplift_field.npz")\n',
     'F16 = np.load(fdir / f"{slug}_uplift_field.npz"); F15 = np.load(REFD / f"{slug}_uplift_field.npz")\n'),
    ('RB = RR.load_bindings(AC / "rough_region_bindings_et_v1.json", slug)\n', 'RB = RR.load_bindings(AC / "rough_region_bindings_all_v1.json", slug)\n'),
])

patch("lone_prominence.py", "lone_prominence_v2.py", [
    ('    python lone_prominence.py <out.json> <label:lem dir> ...\n"""',
     '    python lone_prominence_v2.py <out.json> <slug> <part> <y0> <x0> <h> <w> <label:lem dir> ...   (v2: any sheet and window)\n"""'),
    ('y0, x0, h, w = 2700, 2950, 500, 650\n', 'slug, PART = sys.argv[2], sys.argv[3]\ny0, x0, h, w = (int(v) for v in sys.argv[4:8])\n'),
    ('cls = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_partition.npz")["cls"][sw]\n', 'cls = np.load(RF / PART / f"{slug}_partition.npz")["cls"][sw]\n'),
    ('zr = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)\n',
     'zr = np.load(RF / PART / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)\n'),
    ('for arg in sys.argv[2:]:\n', 'for arg in sys.argv[8:]:\n'),
    ('    z = np.load(AC / d / "ela_tarem_lem.npy").astype(np.float64)\n', '    z = np.load(AC / d / f"{slug}_lem.npy").astype(np.float64)\n'),
])

patch("zoom_plate.py", "zoom_plate_v2.py", [
    ('    python zoom_plate.py <cy0> <cx0> <ch> <cw> <kmpx> <exag> <out.png>\n"""',
     '    python zoom_plate_v2.py <cy0> <cx0> <ch> <cw> <kmpx> <exag> <out.png> <slug> <part> <wy0> <wx0> <v16 field dir> <ref label> <ref lem> <v16 lem>\n(v2: any sheet)\n"""'),
    ('slug, WY0, WX0 = "ela_tarem", 2700, 2950\ncy0, cx0, ch, cw = (int(v) for v in sys.argv[1:5]); kmpx = float(sys.argv[5]); exag = float(sys.argv[6]); outp = sys.argv[7]\n',
     'cy0, cx0, ch, cw = (int(v) for v in sys.argv[1:5]); kmpx = float(sys.argv[5]); exag = float(sys.argv[6]); outp = sys.argv[7]\n'
     'slug, PART, WY0, WX0 = sys.argv[8], sys.argv[9], int(sys.argv[10]), int(sys.argv[11])\nF16D, REFL, REFLEM, V16LEM = sys.argv[12], sys.argv[13], sys.argv[14], sys.argv[15]\n'),
    ('P = np.load(RF / "partition_20260925_v17e_ela_tarem" / f"{slug}_partition.npz")\n', 'P = np.load(RF / PART / f"{slug}_partition.npz")\n'),
    ('zr = np.load(RF / "partition_20260925_v17e_ela_tarem" / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)\n',
     'zr = np.load(RF / PART / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)\n'),
    ('m16 = np.load(AC / "stageC_v16_regions_et" / f"{slug}_uplift_field.npz")["region_m"][sw].astype(np.float64)\n',
     'm16 = np.load(AC / F16D / f"{slug}_uplift_field.npz")["region_m"][sw].astype(np.float64)\n'),
    ('for lab, d in (("record (partition)", None), ("v15 -> driver v18", "lem_v15ref_w1"), ("v16 local envelope -> driver v18", "lem_v16local_w1"), ("v16 regional envelope 60 km -> driver v18", "lem_v16regenv_w1")):\n',
     'for lab, d in (("record (partition)", None), (f"{REFL} -> driver v18", REFLEM), ("v16 (regional envelope 60 km) -> driver v18", V16LEM)):\n'),
])
