"""Query tool: given (lat, lon) return a comprehensive climate/geography report,
optionally for a specific month or as annual/monthly summary.

Usage:  python query_location.py LAT LON [MONTH]
"""
import numpy as np, os, sys, math

BASE = os.path.expanduser("~/mnt/Cëaroi Worldbuilding")
DATA = f"{BASE}/reference/data-archive/v12"
PIPE = f"{DATA}/pipeline"

# ==== Planetary constants ====
DAY_HOURS = 28
YEAR_DAYS = 365.25   # Cëaroi year assumed similar to Earth (specific value from canon; TODO verify)
AXIAL_TILT = 23.5    # deg, canon Earth-like assumption

# ==== Load fields once ====
def load_all():
    fields = {}
    fields['ebm'] = np.load(f"{PIPE}/step1_ebm_v0.npz")
    fields['wind'] = np.load(f"{PIPE}/step2_l5_winds_v0.npz")
    fields['l4'] = np.load(f"{PIPE}/step3_l4_currents_v12.npz")
    fields['l6'] = np.load(f"{DATA}/l6_precip_v12.npz")
    fields['l7'] = np.load(f"{DATA}/l7_koppen_v12.npz")
    fields['l8'] = np.load(f"{DATA}/l8_hydro_v12.npz")
    fields['l9'] = np.load(f"{DATA}/l9_storm_v12.npz")
    fields['diag'] = np.load(f"{PIPE}/derived_diagnostics_v13.npz")
    # v14 additions (surface pressure, monthly DTR, etc.)
    v14_path = f"{PIPE}/derived_diagnostics_v14.npz"
    if os.path.exists(v14_path):
        fields['diag_v14'] = np.load(v14_path)
    # Basin registry
    reg_path = f"{PIPE}/basin_registry.npz"
    if os.path.exists(reg_path):
        fields['basin_registry'] = np.load(reg_path, allow_pickle=True)
    fields['elev'] = np.load(f"{DATA}/g9_elev_v3fix9.npy")
    fields['land'] = np.load(f"{DATA}/g9_land_v3fix9.npy")
    fields['masks'] = np.load(f"{DATA}/g9_masks_v3fix9.npz")
    return fields

def latlon_to_indices(lat, lon, n_rows, n_cols):
    row = int(round((90 - lat) * n_rows / 180 - 0.5))
    row = max(0, min(n_rows-1, row))
    col = int(round((lon % 360) * n_cols / 360 - 0.5))
    col = col % n_cols
    return row, col

def day_length_hours(lat, day_of_year):
    """Analytic day length for planet with 28h day, 365d year, 23.5° tilt."""
    decl = math.radians(AXIAL_TILT) * math.sin(2*math.pi*(day_of_year - 80)/YEAR_DAYS)
    lat_r = math.radians(lat)
    cos_hour = -math.tan(lat_r) * math.tan(decl)
    if cos_hour > 1: return 0.0
    if cos_hour < -1: return DAY_HOURS
    hour_angle = math.acos(cos_hour)
    return DAY_HOURS * hour_angle / math.pi

def solar_noon_zenith(lat, day_of_year):
    """Solar zenith angle at noon (0=overhead, 90=horizon)."""
    decl = math.radians(AXIAL_TILT) * math.sin(2*math.pi*(day_of_year - 80)/YEAR_DAYS)
    return abs(math.degrees(math.radians(lat) - decl))

def query(lat, lon, month=None):
    """Return dict with climate & geography info for given lat/lon."""
    f = load_all()
    out = {"lat": lat, "lon": lon}
    
    # Full-res fields
    N_R_F, N_C_F = f['land'].shape
    r_f, c_f = latlon_to_indices(lat, lon, N_R_F, N_C_F)
    is_land = bool(f['land'][r_f, c_f])
    out["type"] = "land" if is_land else "ocean"
    out["elevation_ft"] = float(f['elev'][r_f, c_f])
    out["elevation_m"] = float(f['elev'][r_f, c_f] * 0.3048)
    
    # Masks
    masks = f['masks']
    for k in ['mtn', 'upland', 'icecap', 'pass', 'valley', 'lake', 'river', 'blight']:
        if k in masks.files and bool(masks[k][r_f, c_f]):
            out.setdefault("terrain_flags", []).append(k)
    
    # Köppen
    kz = f['l7']['KZONE'][r_f, c_f]
    codes = f['l7']['legend_codes']; names = f['l7']['legend_names']
    for cd, nm in zip(codes, names):
        if cd == kz:
            out["koppen_zone"] = f"{nm}"
            break
    
    # Temperature — monthly at full res if available, else from ebm coarse
    ebm = f['ebm']
    if "Tann_ocean_advected" in ebm.files:
        T_ann = float(ebm["Tann_ocean_advected"][r_f, c_f])
        Tmon_adv = ebm["Tmon_ocean_advected"]
        if Tmon_adv.shape[1] != N_R_F:
            # Coarse version — use coarse indices
            r_c, c_c = latlon_to_indices(lat, lon, Tmon_adv.shape[1], Tmon_adv.shape[2])
            Tmon_here = Tmon_adv[:, r_c, c_c]
        else:
            Tmon_here = Tmon_adv[:, r_f, c_f]
    else:
        Tmon_delta = ebm["Tann_feedback_iter1"] - ebm["Tann"]
        T_ann = float(ebm["Tann_feedback_iter1"][r_f, c_f])
        Tmon_here = ebm["Tmon"][:, r_f, c_f] + Tmon_delta[r_f, c_f]
    out["T_annual_C"] = T_ann
    out["T_annual_F"] = T_ann * 9/5 + 32
    out["Tmon_C"] = [round(float(t), 1) for t in Tmon_here]
    out["T_warmest_C"] = float(Tmon_here.max())
    out["T_coldest_C"] = float(Tmon_here.min())
    out["T_range_seasonal_C"] = float(Tmon_here.max() - Tmon_here.min())
    
    # Precip — full res annual, coarse monthly
    Pann = f['l6']['Pann'][r_f, c_f]
    out["P_annual_mm"] = float(Pann)
    Pmon = f['l6']['Pmon']  # coarse
    r_c, c_c = latlon_to_indices(lat, lon, Pmon.shape[1], Pmon.shape[2])
    Pmon_here = Pmon[:, r_c, c_c]
    out["Pmon_mm"] = [round(float(p), 0) for p in Pmon_here]
    out["P_wettest_mm"] = float(Pmon_here.max())
    out["P_driest_mm"] = float(Pmon_here.min())
    
    # Hydrology
    l8 = f['l8']
    out["river_flag"] = int(l8['rivers'][r_f, c_f])
    out["discharge_m3s"] = float(l8['discharge'][r_f, c_f])
    out["is_endorheic"] = bool(l8['endorheic'][r_f, c_f])
    out["is_playa"] = bool(l8['playa'][r_f, c_f])
    out["is_lake"] = bool(l8['lakes'][r_f, c_f])
    out["is_delta"] = bool(l8['deltas'][r_f, c_f])
    out["is_floodplain"] = bool(l8['floodplain'][r_f, c_f])
    out["PET_mm_yr"] = float(l8['PET'][r_f, c_f])
    out["runoff_mm_yr"] = float(l8['runoff_mm'][r_f, c_f])
    
    # Ocean currents (if ocean)
    if not is_land:
        l4 = f['l4']
        for k in ['u_surface', 'v_surface', 'h_thermocline']:
            if k in l4.files:
                out[k] = float(l4[k][r_f, c_f])
        umag = (out.get('u_surface', 0)**2 + out.get('v_surface', 0)**2)**0.5
        out["current_speed_cm_s"] = round(umag * 100, 1)
    
    # Storms
    l9 = f['l9']
    N_R9, N_C9 = l9['warmest_month_sst'].shape
    r9, c9 = latlon_to_indices(lat, lon, N_R9, N_C9)
    out["warmest_month_SST_C"] = float(l9['warmest_month_sst'][r9, c9]) if not is_land else None
    out["TC_genesis_zone"] = bool(l9['tc_genesis_potential'][r9, c9])
    out["monsoon_domain"] = bool(l9['monsoon_domain'][r9, c9])
    itcz_mo = l9['itcz_lat_month']
    out["ITCZ_lat_by_month"] = [round(float(i), 1) for i in itcz_mo]
    
    # Derived
    diag = f['diag']
    r_c2, c_c2 = latlon_to_indices(lat, lon, diag['RH_mon'].shape[1], diag['RH_mon'].shape[2])
    RH_here = diag['RH_mon'][:, r_c2, c_c2]
    snow_here = diag['snow_mon'][:, r_c2, c_c2]
    ice_here = diag['ice_mon'][:, r_c2, c_c2]
    cloud_here = diag['cloud_mon'][:, r_c2, c_c2]
    out["RH_mon_pct"] = [round(float(r), 0) for r in RH_here]
    out["snow_mon_frac"] = [round(float(s), 2) for s in snow_here]
    out["sea_ice_mon"] = [round(float(i), 2) for i in ice_here]
    out["cloud_mon_frac"] = [round(float(c), 2) for c in cloud_here]
    out["growing_season_months"] = int(diag['growing_season_months'][r_f, c_f])
    out["frost_months"] = int(diag['frost_months'][r_f, c_f])
    out["DTR_C"] = float(diag['DTR'][r_f, c_f])
    
    # v14 additions
    if 'diag_v14' in f:
        v14 = f['diag_v14']
        r_c3, c_c3 = latlon_to_indices(lat, lon, v14['DTR_mon'].shape[1], v14['DTR_mon'].shape[2])
        out["DTR_mon_C"] = [round(float(x), 1) for x in v14['DTR_mon'][:, r_c3, c_c3]]
        out["p_surface_mon_hPa"] = [round(float(x), 1) for x in v14['p_surface_mon_hPa'][:, r_c3, c_c3]]
        out["p_surface_ann_hPa"] = round(float(v14['p_surface_ann_hPa'][r_f, c_f]), 1)
    
    # Basin info if on land
    if is_land and 'basin_registry' in f:
        basin_id = int(f['l8']['basins'][r_f, c_f]) if 'basins' in f['l8'].files else 0
        out["basin_id"] = basin_id
        if basin_id > 0:
            reg = f['basin_registry']
            idx = np.where(reg['basin_ids'] == basin_id)[0]
            if len(idx) > 0:
                k = idx[0]
                out["basin"] = {
                    "id": basin_id,
                    "area_km2": float(reg['area_km2'][k]),
                    "peak_discharge_m3s": float(reg['peak_discharge'][k]),
                    "mouth_lat": float(reg['mouth_lat'][k]),
                    "mouth_lon": float(reg['mouth_lon'][k]),
                    "endorheic": bool(reg['endorheic'][k]),
                    "continent": str(reg['continents'][k]),
                }
    
    # Winds
    wind = f['wind']
    if 'tau_u_ann' in wind.files:
        r_w, c_w = latlon_to_indices(lat, lon, wind['tau_u_ann'].shape[0], wind['tau_u_ann'].shape[1])
        out["wind_stress_x_mPa_ann"] = round(float(wind['tau_u_ann'][r_w, c_w] * 1000), 1)
        out["wind_stress_y_mPa_ann"] = round(float(wind['tau_v_ann'][r_w, c_w] * 1000), 1)
        out["wind_speed_ann_ms"] = round((wind['tau_u_ann'][r_w, c_w]**2 + wind['tau_v_ann'][r_w, c_w]**2)**0.5 / (1.42*1.3e-3)**0.5, 1)
    
    # Astronomical (analytic)
    # Solstice = day 172 (NH summer), day 355 (SH summer)
    out["day_length_solstice_summer_hr"] = round(day_length_hours(lat, 172), 2)
    out["day_length_solstice_winter_hr"] = round(day_length_hours(lat, 355), 2)
    out["day_length_equinox_hr"] = round(day_length_hours(lat, 80), 2)
    out["solar_noon_zenith_summer_deg"] = round(solar_noon_zenith(lat, 172), 1)
    out["solar_noon_zenith_winter_deg"] = round(solar_noon_zenith(lat, 355), 1)
    
    # Month-specific highlight
    if month is not None:
        m = month - 1
        out["month_query"] = {
            "month": month,
            "T_C": out["Tmon_C"][m],
            "P_mm": out["Pmon_mm"][m],
            "RH_pct": out["RH_mon_pct"][m],
            "snow_frac": out["snow_mon_frac"][m],
            "sea_ice_present": out["sea_ice_mon"][m] > 0.5,
            "cloud_frac": out["cloud_mon_frac"][m],
            "ITCZ_lat": out["ITCZ_lat_by_month"][m],
            "day_length_hr_typical": round(day_length_hours(lat, 15 + 30*m), 2),
        }
    
    return out

def print_report(q):
    print("="*72)
    print(f"Location: {q['lat']}°N, {q['lon']}°E   [{q['type']}]")
    print("="*72)
    if q['type'] == 'land':
        print(f"Elevation: {q['elevation_m']:.0f} m ({q['elevation_ft']:.0f} ft)")
        if 'terrain_flags' in q: print(f"Terrain: {', '.join(q['terrain_flags'])}")
        if 'koppen_zone' in q: print(f"Köppen: {q['koppen_zone']}")
    else:
        print(f"Ocean, seabed elevation {q['elevation_m']:.0f} m")
    print(f"Temperature: annual mean {q['T_annual_C']:.1f}°C ({q['T_annual_F']:.1f}°F), range {q['T_coldest_C']:.1f} to {q['T_warmest_C']:.1f}°C")
    print(f"Precipitation: {q['P_annual_mm']:.0f} mm/yr; wettest month {q['P_wettest_mm']:.0f}, driest {q['P_driest_mm']:.0f} mm")
    print(f"Monthly T (°C): {q['Tmon_C']}")
    print(f"Monthly P (mm): {q['Pmon_mm']}")
    print(f"Monthly RH (%): {q['RH_mon_pct']}")
    if q['type'] == 'land':
        print(f"Growing season: {q['growing_season_months']} months; frost months: {q['frost_months']}")
        print(f"Snow cover by month: {q['snow_mon_frac']}")
        if q['river_flag'] > 0:
            print(f"River: flag {q['river_flag']}, discharge {q['discharge_m3s']:.0f} m³/s")
        if q['is_endorheic']: print("Endorheic basin (no ocean outlet)")
        if q['is_playa']: print("Playa (salt flat)")
        if q['is_lake']: print("Lake")
    else:
        print(f"Surface current: {q.get('current_speed_cm_s', 0):.1f} cm/s")
        print(f"Thermocline depth: {q.get('h_thermocline', 0):.0f} m")
        print(f"Warmest-month SST: {q.get('warmest_month_SST_C', 'n/a'):.1f}°C")
        print(f"Sea ice by month: {q['sea_ice_mon']}")
    print(f"Cloud cover monthly: {q['cloud_mon_frac']}")
    print(f"Day length: solstice-summer {q['day_length_solstice_summer_hr']}h, winter {q['day_length_solstice_winter_hr']}h, equinox {q['day_length_equinox_hr']}h")
    if q.get('TC_genesis_zone'): print("⚠ In tropical cyclone genesis zone")
    if q.get('monsoon_domain'): print("Monsoon regime")
    if 'basin' in q:
        b = q['basin']
        print(f"Basin: #{b['id']} ({b['continent']}), area {b['area_km2']:.0f} km², peak Q {b['peak_discharge_m3s']:.0f} m³/s at mouth ({b['mouth_lat']:.1f}°, {b['mouth_lon']:.1f}°), {'ENDORHEIC' if b['endorheic'] else 'drains to ocean'}")
    if 'p_surface_ann_hPa' in q:
        print(f"Surface pressure: {q['p_surface_ann_hPa']:.0f} hPa annual mean")
    if 'DTR_mon_C' in q:
        print(f"Diurnal T range (monthly): {q['DTR_mon_C']}")
    if 'month_query' in q:
        m = q['month_query']
        print(f"\n=== Month {m['month']} snapshot ===")
        for k, v in m.items():
            if k != 'month': print(f"  {k}: {v}")
    print("="*72)

if __name__ == "__main__":
    lat = float(sys.argv[1])
    lon = float(sys.argv[2])
    month = int(sys.argv[3]) if len(sys.argv) > 3 else None
    q = query(lat, lon, month)
    print_report(q)
    # Also write JSON
    import json
    tmp = "/tmp/query_result.json"
    with open(tmp, 'w') as f:
        json.dump({k: (v if not isinstance(v, np.ndarray) else v.tolist()) for k, v in q.items()}, f, indent=2, default=str)
    print(f"\n(full JSON: {tmp})")
