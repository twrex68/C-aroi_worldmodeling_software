#!/bin/bash
# Phase B2 rollout driver (v2): one continent, base -> regions -> stream-power -> droplets -> clamp -> render.
# Resumable and idempotent: progress is read from the run's own state files, not from a marker, so a call that is
# cut off by the 180 s device_bash ceiling simply continues next time. usage: b2_rollout.sh SLUG [BUDGET]
set -o pipefail
SL=$1; BUDGET=${2:-110}; B=intermediates/rf1/b1; S=$B/${SL}_eroded_state_b2.npy
left(){ [ $SECONDS -lt $BUDGET ]; }
sp_done(){ python3 -c "import json,os;f='$S.progress.json';print(json.load(open(f))['passes'] if os.path.exists(f) else 0)"; }
dr_done(){ python3 -c "import json,os;f='$S.droplets.json';d=json.load(open(f)) if os.path.exists(f) else {'done':0,'total':1};print('%d %d'%(d['done'],d['total']))"; }
if [ ! -f $B/${SL}_stageA.npy ]; then left || exit 0; echo "== $SL base_a"; \
  python3 scripts/l3_continent_rf1.py $SL --stage a --apron-cap 800 --fjord-shape 1.8 --fjord-shrink 9 --fjord-minor-ceil 1500 | tail -2 || exit 1; fi
if [ ! -f $B/${SL}_base_pre_erosion.npy ]; then left || exit 0; echo "== $SL base_b"; \
  python3 scripts/l3_continent_rf1.py $SL --stage b --ridge-amp 1200 | tail -1 || exit 1; fi
if [ ! -f $B/${SL}_erosion_regions.npz ]; then left || exit 0; echo "== $SL regions"; \
  python3 scripts/l3_erosion_regions.py $SL || exit 1; fi
while [ "$(sp_done)" -lt 8 ]; do left || { echo "budget: sp at $(sp_done)/8"; exit 0; }
  R=""; [ "$(sp_done)" -gt 0 ] && R="--resume"; echo "== $SL stream-power from $(sp_done)/8"
  python3 scripts/l3_fluvial_rf1.py $SL --K 200 --iters 8 --passes 4 --seed-noise 40 --seed-wl-km 64 --regions --droplets 0 --tag _b2 $R | tail -1 || exit 1; done
while true; do read d t <<< "$(dr_done)"; [ $(( (t-d)*100/t )) -ge 1 ] || break   # a sub-1% tail chunk is not worth another call
  left || { echo "budget: droplets $d/$t"; exit 0; }; echo "== $SL droplets $d/$t"
  python3 scripts/l3_fluvial_rf1.py $SL --K 200 --iters 8 --regions --droplets 1.5 --brush 3 --droplet-chunk 40000000 --tag _b2 --resume --droplet-only | tail -1 || echo '(non-zero exit after chunk save - numba teardown; progress checked below)'; done
if [ ! -f intermediates/rf1/cont_elev_${SL}_rf1.npy ]; then left || exit 0; echo "== $SL finalize"
  F=$(ls -t $B/${SL}_eroded_K200*_b2.npy 2>/dev/null | head -1); [ -z "$F" ] && F=$S
  python3 scripts/l3_b1_finalize.py $SL "$F" | tail -1 || exit 1
  python3 scripts/l3_b1_render.py $SL intermediates/rf1/cont_elev_${SL}_rf1.npy | head -9 || exit 1; fi
echo "$SL COMPLETE (${SECONDS}s)"
