#!/bin/bash
# Phase B2 rollout, build v5 (taper R-B1-7c + authored hills R-B1-9 + fixed dissection normalisation).
# Resumable and idempotent; progress lives in per-step marker files so a re-run of an already-built
# continent is a no-op even though its outputs from build v4 are still on disk.
# usage: b2_rollout_v5.sh SLUG [BUDGET_SECONDS]
set -o pipefail
SL=$1; BUDGET=${2:-120}; B=intermediates/rf1/b1; P=$B/_pre-rerun; S=$B/${SL}_eroded_state_b2.npy; V=$B/.v5_$SL
left(){ [ $SECONDS -lt $BUDGET ]; }
sp_done(){ python3 -c "import json,os;f='$S.progress.json';print(json.load(open(f))['passes'] if os.path.exists(f) else 0)"; }
dr_done(){ python3 -c "import json,os;f='$S.droplets.json';d=json.load(open(f)) if os.path.exists(f) else {'done':0,'total':1};print('%d %d'%(d['done'],d['total']))"; }

if [ ! -f ${V}.backed ]; then                       # data-preservation rule: keep v4 before anything overwrites it
  mkdir -p $P
  for f in ${SL}_stageA ${SL}_plain ${SL}_base_pre_erosion ${SL}_eroded_state_b2 ${SL}_upland; do
    [ -f $B/$f.npy ] && cp -n $B/$f.npy $P/${f}_v4-pretaper.npy; done
  [ -f $B/${SL}_erosion_regions.npz ] && cp -n $B/${SL}_erosion_regions.npz $P/${SL}_erosion_regions_v4-pretaper.npz
  [ -f $B/${SL}_base_stats.json ] && cp -n $B/${SL}_base_stats.json $P/${SL}_base_stats_v4-pretaper.json
  [ -f $B/${SL}_B1_acceptance.json ] && cp -n $B/${SL}_B1_acceptance.json $P/${SL}_B1_acceptance_v4-pretaper.json
  [ -f intermediates/rf1/cont_elev_${SL}_rf1.npy ] && cp -n intermediates/rf1/cont_elev_${SL}_rf1.npy $P/cont_elev_${SL}_rf1_v4-pretaper.npy
  printf '{"passes": 0}' > $S.progress.json; printf '{"done": 0, "total": 1}' > $S.droplets.json
  touch ${V}.backed; echo "== $SL v4 backed up to _pre-rerun, erosion progress reset"
fi
if [ ! -f ${V}.a ]; then left || exit 0; echo "== $SL base_a"
  python3 scripts/l3_continent_rf1.py $SL --stage a --apron-cap 800 --fjord-shape 1.8 --fjord-shrink 9 --fjord-minor-ceil 1500 | tail -3 || exit 1; touch ${V}.a; fi
if [ ! -f ${V}.b ]; then left || exit 0; echo "== $SL base_b"
  python3 scripts/l3_continent_rf1.py $SL --stage b --ridge-amp 1200 | tail -1 || exit 1; touch ${V}.b; fi
if [ ! -f ${V}.r ]; then left || exit 0; echo "== $SL regions"
  python3 scripts/l3_erosion_regions.py $SL || exit 1; touch ${V}.r; fi
while [ "$(sp_done)" -lt 8 ]; do left || { echo "budget: $SL sp at $(sp_done)/8"; exit 0; }
  R=""; [ "$(sp_done)" -gt 0 ] && R="--resume"; echo "== $SL stream-power from $(sp_done)/8"
  python3 scripts/l3_fluvial_rf1.py $SL --K 200 --iters 8 --passes 4 --seed-noise 40 --seed-wl-km 64 --regions --droplets 0 --tag _b2 $R | tail -1 || exit 1; done
while true; do read d t <<< "$(dr_done)"; [ $(( (t-d)*100/t )) -ge 1 ] || break
  left || { echo "budget: $SL droplets $d/$t"; exit 0; }; echo "== $SL droplets $d/$t"
  python3 scripts/l3_fluvial_rf1.py $SL --K 200 --iters 8 --regions --droplets 1.5 --brush 3 --droplet-chunk 40000000 --tag _b2 --resume --droplet-only | tail -1 || echo '(non-zero exit after chunk save - numba teardown)'; done
if [ ! -f ${V}.f ]; then left || exit 0; echo "== $SL finalize"
  F=$(ls -t $B/${SL}_eroded_K200*_b2.npy 2>/dev/null | head -1); [ -z "$F" ] && F=$S
  python3 scripts/l3_b1_finalize.py $SL "$F" | tail -1 || exit 1
  # the render SIGFPEs on its first invocation after finalize on some sheets (alturasia, maris) and
  # succeeds on an immediate re-run; retry once rather than failing the whole rollout. 2026-09-18
  python3 scripts/l3_b1_render.py $SL intermediates/rf1/cont_elev_${SL}_rf1.npy | head -8 || \
    python3 scripts/l3_b1_render.py $SL intermediates/rf1/cont_elev_${SL}_rf1.npy | head -8 || exit 1

  touch ${V}.f; fi
echo "$SL v5 COMPLETE (${SECONDS}s)"
