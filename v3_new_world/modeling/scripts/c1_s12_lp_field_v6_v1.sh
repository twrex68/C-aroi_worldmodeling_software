#!/usr/bin/env bash
# S12 (2026-09-26, R103): the LP field of the rebuild, three tracked runs in sequence, then chain Q5.
#   1. c1_rough_region_bindings_v2  -> rf1/rough_region_bindings_20260926_v2   (R103-2: the four further tilts; KE-1 excluded)
#   2. c1_fjord_regions_v3 --extend LP-3 -> rf1/fjord_regions_20260926_v2_lp    (R103-1: the R94 tail over LP-3 as its own
#                                                                                 region, w tapering within 30 km of the Carrand)
#   3. l3_uplift_field_v17 (chain Q2's arguments + both) -> rf1/uplift_field_20260926_v6_lp
#   then a bit-exact check against agent C's proven scratch field, then chain Q5 (LP v7) on that field.
cd "$(dirname "$0")"
RF="../intermediates/rf1"
T="python c1_tracked_run_v2.py --retries 2"
WORK="$1"
[ -n "$WORK" ] || { echo "usage: $0 <fresh work root for chain Q5>"; exit 2; }
echo "== LP FIELD v6 START $(date +%H:%M:%S)"
[ -d "$RF/rough_region_bindings_20260926_v2" ] || $T --authority "R103-2 (ADQ-125 a: the four further tilts); R101-1; R102-1/2; R100-2 (KE-1 excluded)" --why "the all-sheet regions file v2: v1 plus the R103-2 tilts (UA-3 toward 0, KE-2 toward 225, SI-3 from 270, LP-8 drop 0.3)" \
  -- c1_rough_region_bindings_v2.py --src $RF/rough_country_bindings_20260926_v1/bindings.json --out $RF/rough_region_bindings_20260926_v2 --exclude KE-1
[ -d "$RF/fjord_regions_20260926_v2_lp" ] || $T --authority "R103-1 (ADQ-124 a: LP-3 is fjordland high country); R94; R100-2 (the Carrand controls)" --why "the LP fjord regions v3: v1 plus the R94 southern tail over LP-3 as its own region (its own fit group), w tapering within 30 km of the Carrand" \
  -- c1_fjord_regions_v3.py --slug lp --merge-km 800 --close-km 400 --taper-km 150 --wobble-km 90 --axis snap --extend $RF/rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json LP-3 --extend-taper-km 150 --out $RF/fjord_regions_20260926_v2_lp
[ -d "$RF/uplift_field_20260926_v6_lp" ] || $T --authority "R100-2 / R102-1 (regions, the regional envelope); R103-1/2 (LP-3 fjordland, the tilts); R101-1" --why "Stage C v17 on LP with the regions file v2 and the fjord regions v3 (LP-3 as fjordland): the field of the LP rebuild (chain Q5)" \
  -- l3_uplift_field_v17.py --slug lp --part $RF/partition_20260924_v17d_lp --ruled $RF/range_types_ruled_20260925_v4 --atlas $RF/range_atlas_20260924_v1 --fjord-regions $RF/fjord_regions_20260926_v2_lp --lone-uplands --island-uplands --release-upland-passes --lc-sigma-km 45 --lc-k 3.0 --regions $RF/rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json --region-env-sigma-km 60 --out $RF/uplift_field_20260926_v6_lp
python - <<'PYEOF'
import numpy as np, os, sys
AC=r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_C"
a=r"..\intermediates\rf1\uplift_field_20260926_v6_lp\lp_uplift_field.npz"; b=os.path.join(AC,"stageC_v17_lp_v3","lp_uplift_field.npz")
if os.path.exists(a) and os.path.exists(b):
    A=np.load(a); B=np.load(b); bad=[k for k in A.files if k not in B.files or not np.array_equal(A[k],B[k])]
    print("LP v6 field vs agent C stageC_v17_lp_v3: keys", len(A.files), "mismatch", bad)
    if bad: sys.exit(3)
else:
    print("compare skipped: missing", a if not os.path.exists(a) else b); sys.exit(4)
PYEOF
rc=$?
[ $rc -eq 0 ] || { echo "== LP FIELD CHECK FAILED rc $rc; chain Q5 NOT launched"; exit $rc; }
echo "== LP FIELD v6 DONE $(date +%H:%M:%S); launching chain Q5"
bash c1_s12_chain_q5_v1.sh "$WORK"
