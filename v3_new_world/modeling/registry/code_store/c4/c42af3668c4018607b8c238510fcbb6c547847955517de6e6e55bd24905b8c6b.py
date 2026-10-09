"""Patcher (S12): plates_lem_sweep_v3 -> v4. The lone-identity test, third form (architecture §D: 'one summit per lone,
at its tier cap'): the highest cell equals the record summit +-1 m AND every cell within 0.5 m of it lies within 5 km of
it (a flat or twin-knobbed top is ONE summit; separate lower peaks are allowed). v3's first form (one 0.5-m cluster)
split twin knobs under a metre apart; its second (one 20-m cluster) counted genuine secondary peaks."""
from pathlib import Path
S = Path(__file__).resolve().parents[1]
p = (S / "plates_lem_sweep_v3.py").read_text(encoding="utf-8")
p = p.replace('"""\nplates_lem_sweep_v3.py --', '"""\nplates_lem_sweep_v4.py -- v3 with the lone-identity test: highest cell = the record summit +-1 m and all\n'
              'cells within 0.5 m of it within 5 km (one summit; secondary peaks allowed).\n\nplates_lem_sweep_v3.py --', 1)
old = """                    _, nc_ = ndimage.label(m_ & (zz_ >= top_ - SUMMIT_TOL_M), np.ones((3, 3), bool))
                    bad_ += int(nc_ != 1 or abs(top_ - float(zr_[m_].max())) > 1.0)"""
assert p.count(old) == 1
new = """                    ty_, tx_ = np.nonzero(m_ & (zz_ >= top_ - 0.5))
                    iy_, ix_ = np.unravel_index(np.argmax(np.where(m_, zz_, -np.inf)), zz_.shape)
                    spread_km = float(np.max(np.hypot(ty_ - iy_, tx_ - ix_))) * r["step_km"] if ty_.size else 0.0
                    bad_ += int(spread_km > 5.0 or abs(top_ - float(zr_[m_].max())) > 1.0)"""
p = p.replace(old, new, 1)
(S / "plates_lem_sweep_v4.py").write_text(p, encoding="utf-8"); print("v4 written")
