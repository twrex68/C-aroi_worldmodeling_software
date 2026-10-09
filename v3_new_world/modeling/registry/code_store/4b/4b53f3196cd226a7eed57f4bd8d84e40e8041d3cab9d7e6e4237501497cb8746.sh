#!/usr/bin/env bash
# S12 chain H (R88-2): the range atlas + the type proposal as tracked generations (after the sweep, chain G4).
cd "$(dirname "$0")"
RF="../intermediates/rf1"
until grep -q "CHAIN G4 DONE" "$TEMP/chain_g4.log"; do sleep 30; done
python c1_tracked_run_v2.py --authority "R88-2" --why "numbered range atlas (evidence per author-circled range) for the mountain-type recheck" \
  -- c1_range_atlas_v1.py --out "$RF/range_atlas_20260924_v1" 2>&1 | tail -3
python c1_tracked_run_v2.py --authority "R88-2" --why "integrator's proposed mountain type + front side per range, for the author's ruling (ADQ-91)" \
  -- c1_range_type_proposal_v1.py --atlas "$RF/range_atlas_20260924_v1" --out "$RF/range_type_proposal_20260924_v1" 2>&1 | tail -3
echo "== CHAIN H DONE"
