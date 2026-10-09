"""Chain v6 = chain v5 + the spike grade (R110-1) before the collapse. Rewritten with the Write tool (2026-10-01): the first v6,
generated through a bash heredoc, carried a literal backslash-n instead of a line continuation in the spike step, so the step's
command was malformed and the tracked runner exited at once (no generation was written). This file regenerates v6 from v5."""
import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
src = io.open("c1_s12_rollout_v5.sh", encoding="utf-8").read()
BS = "\\"   # one backslash
NL = "\n"
reps = [
    ("# S12 ROLLOUT chain v5 (2026-10-01, R108-1 / audit F72):",
     "# S12 ROLLOUT chain v6 (2026-10-01, R110-1 / audit F74): chain v5 + the SPIKE GRADE after Stage F, before the collapse" + NL +
     "#   (l3_spike_grade_v1: a 1-3-cell group standing > 1,100 m above its whole ring, outside the range / lone stamps, is replaced by" + NL +
     "#   the harmonic grade of its neighbours -- 'flatten and grade to neighbours', ADQ-159). v5's text follows." + NL +
     "# S12 ROLLOUT chain v5 (2026-10-01, R108-1 / audit F72):"),
    ('CC="$RF/sea_cliff_collapse_${G}_$slug"; SCC="$RF/sea_cliff_check_v2_${G}_$slug"   # v5',
     'CC="$RF/sea_cliff_collapse_${G}_$slug"; SCC="$RF/sea_cliff_check_v2_${G}_$slug"   # v5' + NL + 'SPK="$RF/spike_grade_${G}_$slug"   # v6'),
    ('  [ -d "$CC" ] || [ ! -d "$V17" ] || step "sea_cliff_collapse_$slug"',
     '  [ -d "$SPK" ] || [ ! -d "$V17" ] || step "spike_grade_$slug" $T --authority "R110-1 (ADQ-159: flatten and grade to neighbours); audit D36" --why "isolated spikes (more than 1,100 m above their whole ring, outside the stamps) graded to their neighbours after Stage F, $slug" ' + BS + NL +
     '    -- l3_spike_grade_v1.py --slug $slug --heights "$V17/${slug}_elev_v17.npy" --partition $PART --out "$SPK" --min-excess-m 1100 --max-cells 3' + NL +
     '  [ -d "$CC" ] || [ ! -d "$SPK" ] || step "sea_cliff_collapse_$slug"'),
    ('    -- l3_sea_cliff_collapse_v1.py --slug $slug --heights "$V17/${slug}_elev_v17.npy"',
     '    -- l3_sea_cliff_collapse_v1.py --slug $slug --heights "$SPK/${slug}_elev_despiked.npy"'),
    ('usage: bash c1_s12_rollout_v5.sh', 'usage: bash c1_s12_rollout_v6.sh'),
]
out = src
for old, new in reps:
    n = out.count(old); assert n == 1, (n, old[:70])
    out = out.replace(old, new, 1)
assert "\\n    --" not in out, "literal backslash-n left"
io.open("c1_s12_rollout_v6.sh", "w", encoding="utf-8", newline="\n").write(out)
print("rewrote chain v6", len(out))
