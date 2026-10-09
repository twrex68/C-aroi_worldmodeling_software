#!/bin/bash
# run_chain.sh TAG PASSES [NOSEAS]
# One outer pass = sea temperature -> q_ocean -> EBM -> 2-D field -> winds -> thermo constants
#                  -> ocean -> thermocline -> advection -> SST.
# Pass 1 seeds the 2-D field from the previous chain's winds; every later pass uses its own.
set -e
TAG=$1; PASSES=${2:-2}; NOSEAS=${3:-0}
cd "$(dirname "$0")/chain_$TAG"
for f in g9_land_v11b.npy g9_elev_v13.npz helpers_v11.py g9_bathy_v13.npy g9_bathy_v15.npy \
         l5_winds_v20.npz sst_overturning_v20.npz sst_overturning_v20_report.json; do
  [ -e "../$f" ] && ln -sf "../$f" . || true
done
SEED_W=l5_winds_v20.npz; SEED_S=sst_overturning_v20.npz
for p in $(seq 1 $PASSES); do
  echo "=== $TAG pass $p ==="
  if [ "$NOSEAS" = "1" ]; then
    python3 - <<EOF
import numpy as np
N,M=2625,5250
LAT=np.linspace(90-90/N,-90+90/N,N)
np.savez_compressed("q_ocean_$TAG.npz", Q=np.zeros((N,M),np.float32),
  Q_zonal=np.zeros(N,np.float32), lat=LAT.astype(np.float32),
  _meta=np.array(["OPEN NORTH control: no walls, no sill overflow, Q_ocean identically zero."]))
EOF
  else
    # Pass 1 has no fields of its own yet, so the sea solve is seeded from the previous
    # chain's EBM, thermocline and overflow report. That is an INITIAL ITERATE, not an
    # inherited field: every later pass uses this chain's own, and the movement between
    # passes is reported so the seed's influence is visible rather than assumed away.
    if [ -f ebm_$TAG.npz ]; then
      SEA_OVR=sst_overturning_$TAG\_report.json; SEA_TH=l4_thermocline_$TAG.npz; SEA_EBM=ebm_$TAG.npz
    else
      SEA_OVR=../sst_overturning_v20_report.json; SEA_TH=../l4_thermocline_v20.npz; SEA_EBM=../ebm_v20.npz
    fi
    B_SEA=15 OVR=$SEA_OVR THERMO=$SEA_TH EBM=$SEA_EBM \
      OUT=sea_temperature_$TAG.npz python3 sea_temperature_$TAG.py > log_sea_$p.txt 2>&1
    B_SEA=15 SEATEMP=sea_temperature_$TAG.npz THERMO=$SEA_TH OVR=$SEA_OVR \
      python3 q_ocean_$TAG.py > log_q_$p.txt 2>&1
  fi
  QOCEAN=q_ocean_$TAG.npz python3 ebm_$TAG.py > log_ebm_$p.txt 2>&1
  # use this chain's own fields as soon as they exist, so re-invoking the runner CONTINUES
  # the iteration instead of restarting it from the seed
  if [ -f l5_winds_$TAG.npz ]; then W=l5_winds_$TAG.npz; else W=$SEED_W; fi
  if [ -f sst_overturning_$TAG.npz ]; then S=sst_overturning_$TAG.npz; else S=$SEED_S; fi
  python3 ebm_2d_$TAG.py ebm_zonal_$TAG.npz $W ebm_$TAG.npz $S > log_2d_$p.txt 2>&1
  python3 l5_winds_$TAG.py            > log_w_$p.txt 2>&1
  python3 thermo_constants_$TAG.py    > log_t_$p.txt 2>&1
  python3 l4_ocean_$TAG\_islands.py   > log_o_$p.txt 2>&1
  L4SRC=l4_ocean_$TAG.npz python3 l4_thermocline_$TAG.py > log_tc_$p.txt 2>&1
  # the comparison report both later steps print against: seed it on pass 1
  [ -f sst_overturning_$TAG\_report.json ] || cp ../sst_overturning_v20_report.json sst_overturning_$TAG\_report.json
  python3 l4_advect_relax_$TAG.py     > log_a_$p.txt 2>&1
  python3 sst_overturning_$TAG.py     > log_s_$p.txt 2>&1
  N=$(ls pass*_sst_report.json 2>/dev/null | wc -l); N=$((N+1))
  cp sst_overturning_$TAG\_report.json pass$N\_sst_report.json
  grep -A6 "THE FOUR COASTS" log_s_$p.txt | tail -5
done
