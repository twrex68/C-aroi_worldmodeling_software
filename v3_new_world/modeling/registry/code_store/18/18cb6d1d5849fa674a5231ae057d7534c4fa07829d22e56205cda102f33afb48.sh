#!/bin/bash
# Build v6 finalize+render: R-B1-10 pit fill, corrected _meta, integrity stamp, per-sheet crops.
# Re-runs finalize from each sheet's ERODED source (not from the v5 output) so nothing is patched
# in place. v5 products are preserved in _pre-rerun/*_v5-prepitfill.* before anything overwrites.
# usage: b2_finalize_v6.sh SLUG
set -o pipefail
SL=$1; D=intermediates/rf1; B=$D/b1; P=$B/_pre-rerun; V=$B/.v6_$SL
mkdir -p $P
if [ ! -f ${V}.backed ]; then
  cp -n $D/cont_elev_${SL}_rf1.npy        $P/cont_elev_${SL}_rf1_v5-prepitfill.npy  2>/dev/null
  cp -n $D/cont_elev_${SL}_rf1_meta.json  $P/cont_elev_${SL}_rf1_meta_v5-prepitfill.json 2>/dev/null
  cp -n $B/${SL}_B1_acceptance.json       $P/${SL}_B1_acceptance_v5-prepitfill.json 2>/dev/null
  cp -n $B/_B1_relief_${SL}.jpg           $P/_B1_relief_${SL}_v5-prepitfill.jpg 2>/dev/null
  touch ${V}.backed; echo "== $SL v5 preserved in _pre-rerun"
fi
if [ ! -f ${V}.f ]; then
  F=$(ls -t $B/${SL}_eroded_K200*_b2.npy 2>/dev/null | head -1); [ -z "$F" ] && F=$B/${SL}_eroded_state_b2.npy
  echo "== $SL finalize v6 from $(basename $F)"
  python3 scripts/l3_b1_finalize.py $SL "$F" || exit 1
  touch ${V}.f
fi
if [ ! -f ${V}.rr ]; then
  # the renderer imports cv2 and can take a machine SIGFPE (derivations/13_render_sigfpe.md);
  # it is a lottery, not a logic error, so retry. Never pipe it through head - that hides the exit.
  for try in 1 2 3; do
    echo "== $SL render (attempt $try)"
    if python3 scripts/l3_b1_render.py $SL $D/cont_elev_${SL}_rf1.npy > $B/_v6_render_${SL}.try${try}.log 2>&1; then
      touch ${V}.rr; break
    fi
    echo "   attempt $try failed rc=$? -- $(tail -2 $B/_v6_render_${SL}.try${try}.log | tr "\n" " ")"
  done
  [ -f ${V}.rr ] || { echo "$SL RENDER FAILED 3x"; exit 1; }
fi
echo "$SL v6 COMPLETE"
