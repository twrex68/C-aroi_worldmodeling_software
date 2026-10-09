import numpy as np
p = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1\l8_water_balance_20260923_v1_a1\water_balance_v1.npz"
z = np.load(p)
s = z["soil"]; lat = z["lat"]
err = (z["P_year"] - z["Q_year"] - z["AET_year"])
e = err[s]
LA = np.repeat(lat[:, None], s.shape[1], 1)[s]
swe = z["swe_phases"]
sw_end, sw_min = swe[-1][s], swe.min(0)[s]
print("cells |err|>5 mm:", int((np.abs(e) > 5).sum()), "of", e.size)
big = np.abs(e) > 5
print("  sign: positive (storage gain)", int((e[big] > 0).sum()), " negative", int((e[big] < 0).sum()))
print("  their lat range", LA[big].min() if big.any() else None, LA[big].max() if big.any() else None)
print("  their min-SWE over year: p10/p50/p90", np.percentile(sw_min[big], [10, 50, 90]) if big.any() else None)
print("  err p50/p99/max", np.percentile(np.abs(e[big]), [50, 99]), np.abs(e).max())
print("  permanent snow cells (min SWE>10):", int((sw_min > 10).sum()), " of which err>5:", int(((sw_min > 10) & big).sum()))
