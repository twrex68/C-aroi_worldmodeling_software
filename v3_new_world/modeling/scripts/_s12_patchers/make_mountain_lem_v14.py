"""Patcher (S12, LP v4, 2026-09-26): l3_mountain_lem_v13 -> v14.
 (1) ONE SUMMIT PER PLATEAU LONE. The v8 rule (R22: secondary tops within SUMMIT_BAND_M of a lone's summit and more
     than SUMMIT_SEP_KM away are lowered) sat inside the linear-rescale branch, which plateau lones skip since v12 (they
     take the additive summit correction instead). With the v13 lone-cluster uplands (membership 45 km) more lones stand
     on plateaus, and on LP v4 two of them kept twin tops: lone 47 (y855 x2275, 3,421.1 m, tops 107.5 km apart) and lone
     148 (y1966 x6133, 18.9 km apart); the one-summit gate went red. The rule now runs for every lone.
The tile arithmetic is unchanged (same signature: v13 tiles resume)."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_mountain_lem_v13.py").read_text(encoding="utf-8")
HEAD = '"""' + NL + 'l3_mountain_lem_v13.py --'
assert p.count(HEAD) == 1
p = p.replace(HEAD, '"""' + NL + 'l3_mountain_lem_v14.py -- v13 with the one-summit rule applied to plateau lones too (LP v4 kept two twin-topped' + NL
              + 'plateau lones).' + NL + NL + 'l3_mountain_lem_v13.py --', 1)
OLD = NL.join([
    "        if ach - bl > 1.0:",
    "            rl = float(np.clip((top - bl) / (ach - bl), HILL_CLIP[0], 5.0))   # lones: the free relief can exceed 5x the record (family acc)",
    "            zi[m] = bl + np.maximum(zi[m] - bl, 0.0) * rl + np.minimum(zi[m] - bl, 0.0)",
    "            # v8: one summit per lone (R22): secondary tops within SUMMIT_BAND_M of the top and > SUMMIT_SEP_KM away are lowered",
    "            t_ = float(zi[m].max())",
    "            iy_, ix_ = np.unravel_index(np.argmax(np.where(m, zi, -np.inf)), zi.shape)",
    "            yy_, xx_ = np.nonzero(m & (zi >= t_ - SUMMIT_BAND_M))",
    "            far_ = np.hypot(yy_ - iy_, xx_ - ix_) * step > SUMMIT_SEP_KM",
    "            if far_.any():",
    "                zi[yy_[far_], xx_[far_]] = t_ - SUMMIT_BAND_M",
    "                n_sec += int(far_.sum())",
    ""])
NEW = NL.join([
    "        if ach - bl > 1.0:",
    "            rl = float(np.clip((top - bl) / (ach - bl), HILL_CLIP[0], 5.0))   # lones: the free relief can exceed 5x the record (family acc)",
    "            zi[m] = bl + np.maximum(zi[m] - bl, 0.0) * rl + np.minimum(zi[m] - bl, 0.0)",
    "        if ach - bl > 1.0 or plat_:",
    "            # v8: one summit per lone (R22): secondary tops within SUMMIT_BAND_M of the top and > SUMMIT_SEP_KM away are lowered",
    "            # (v14: plateau lones too -- they skip the linear rescale above)",
    "            t_ = float(zi[m].max())",
    "            iy_, ix_ = np.unravel_index(np.argmax(np.where(m, zi, -np.inf)), zi.shape)",
    "            yy_, xx_ = np.nonzero(m & (zi >= t_ - SUMMIT_BAND_M))",
    "            far_ = np.hypot(yy_ - iy_, xx_ - ix_) * step > SUMMIT_SEP_KM",
    "            if far_.any():",
    "                zi[yy_[far_], xx_[far_]] = t_ - SUMMIT_BAND_M",
    "                n_sec += int(far_.sum())",
    ""])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)
out = S / "l3_mountain_lem_v14.py"
assert not out.exists(), "v14 exists: never regenerate a driver in use"
out.write_text(p, encoding="utf-8")
print("wrote", out)
