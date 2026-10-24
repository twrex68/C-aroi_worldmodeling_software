"""Independent readback and contextual plate for the first LP bounded smoke.

REUSE CHECK: searched the existing driver plate, LP window verification and
S13 author plate workflow. The stock driver plate lacks readable context;
the verification script checks source hashes but does not inspect saved Stage D
arrays; the author plate workflow targets final geography. This one-off
readback/diagnostic plate retains the saved-result checks without becoming a
producer, runner or release renderer.
"""

import hashlib
import json
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap

ROOT = Path(__file__).resolve().parents[4]
FIELD = ROOT / "v3_new_world/modeling/intermediates/rf1/uplift_field_20261024_lp_native_windows_g53_g68_v33"
RESULT = ROOT / "v3_new_world/modeling/intermediates/rf1/mountain_lem_20261024_lp_native_smoke_g53_multi_v47"
OUT = ROOT / "Review/overlays and ai output/LP_bounded_requalification_20261024"


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    report = json.loads((RESULT / "report.json").read_text(encoding="utf-8"))
    table = json.loads((FIELD / "lp_uplift_table.json").read_text(encoding="utf-8"))
    review = next(r for r in table["verified_native_windows"] if r["group_number"] == 53)
    y, x, h, w = review["window_yxhw"]
    assert [y, x, h, w] == report["window"] == [1536, 4480, 256, 128]
    assert digest(FIELD / "lp_uplift_field.npz") == review["field_sha256"]
    with np.load(FIELD / "lp_uplift_field.npz", allow_pickle=False) as f:
        s = np.s_[y:y + h, x:x + w]
        wet = f["source_selected_water"][s]
        island = f["source_water_island"][s]
        bank = f["source_bank_active"][s]
        surface = f["source_water_surface_m"][s]
        minimum = f["source_minimum_land_height_m"][s]
        ceiling = f["ceiling"][s]
        protect = f["protect"][s]
    start = np.load(RESULT / "lp_lem_start.npy", allow_pickle=False)
    final = np.load(RESULT / "lp_lem.npy", allow_pickle=False)
    raw = np.load(RESULT / "lp_lem_raw.npy", allow_pickle=False)
    domain = np.load(RESULT / "lp_lem_domain.npy", allow_pickle=False)
    assert start.shape == final.shape == raw.shape == domain.shape == (h, w)
    assert np.isfinite(final).all()
    assert not np.any(wet & island)
    assert np.array_equal(final[protect], start[protect])
    assert np.max(np.abs(final[wet].astype(np.float64) - surface[wet])) <= 1e-4
    finite_floor = np.isfinite(minimum) & ~wet
    assert not np.any(final[finite_floor] < minimum[finite_floor] - 1e-4)
    assert not np.any(final > ceiling + 1e-4)
    gates = report["gates"]
    assert gates["source_minimum_respected"] and gates["protection_bit_exact"]
    assert gates["held_bit_exact"] and gates["ceiling_zero_exceedance"]
    assert gates["outlet_connected"]
    assert report["params"]["max_steps"] == 5
    assert report["all_green"] is False
    assert gates["one_summit_per_lone"] is False

    OUT.mkdir(parents=True, exist_ok=True)
    metadata = {
        "schema": "lp-bounded-smoke-independent-review-v1",
        "status": "structural_pass_science_pending",
        "field_sha256": review["field_sha256"],
        "result": str(RESULT.relative_to(ROOT)),
        "window_yxhw": [y, x, h, w],
        "saved_array_sha256": {name: digest(RESULT / name) for name in
                               ("lp_lem_start.npy", "lp_lem.npy", "lp_lem_raw.npy", "lp_lem_domain.npy")},
        "wet_cells": int(wet.sum()), "island_cells": int(island.sum()),
        "bank_cells": int(bank.sum()), "growth_domain_cells": int(domain.sum()),
        "protected_cells_exact": int(protect.sum()),
        "source_floor_breaches": int(np.count_nonzero(final[finite_floor] < minimum[finite_floor] - 1e-4)),
        "ceiling_breaches": int(np.count_nonzero(final > ceiling + 1e-4)),
        "gates": gates,
        "lone_summit_violations": report["lone_summit_violations"],
        "reason": "five-step smoke without the optional lone-prominence fit; full-duration science gate remains open",
    }
    temporary = OUT / "INDEPENDENT_CHECK.json.tmp"
    with temporary.open("w", encoding="utf-8") as stream:
        json.dump(metadata, stream, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, OUT / "INDEPENDENT_CHECK.json")

    extent = [x, x + w, y + h, y]
    fig, axes = plt.subplots(2, 2, figsize=(13.4, 12.2))
    fig.subplots_adjust(left=0.08, right=0.93, top=0.91, bottom=0.12, hspace=0.30, wspace=0.29)
    vmin = float(np.percentile(start, 1))
    vmax = float(np.percentile(np.r_[start.ravel(), final.ravel()], 99))
    for ax, data, title in [(axes[0, 0], start, "A  Exact source start (m)"),
                            (axes[0, 1], final, "B  Saved Stage D surface (m)")]:
        im = ax.imshow(data, cmap="terrain", vmin=vmin, vmax=vmax, extent=extent, origin="upper")
        ax.contour(np.arange(x, x + w), np.arange(y, y + h), wet.astype(int), levels=[0.5],
                   colors=["#00b6df"], linewidths=0.85)
        ax.contour(np.arange(x, x + w), np.arange(y, y + h), island.astype(int), levels=[0.5],
                   colors=["#ffdc55"], linewidths=0.9)
        ax.set_title(title)
        fig.colorbar(im, ax=ax, shrink=0.78, label="elevation m")
    change = final - start
    change_lim = max(1.0, float(np.percentile(np.abs(change[domain]), 99)) if domain.any() else 1.0)
    im = axes[1, 0].imshow(change, cmap="RdBu_r", vmin=-change_lim, vmax=change_lim,
                           extent=extent, origin="upper")
    axes[1, 0].set_title("C  Saved surface minus source start (m)")
    fig.colorbar(im, ax=axes[1, 0], shrink=0.78, label="change m")
    categories = np.zeros((h, w), np.uint8)
    categories[domain] = 1
    categories[bank] = 2
    categories[wet] = 3
    categories[island] = 4
    cmap = ListedColormap(["#e8e5df", "#706f6a", "#68ab67", "#54b9e1", "#f7ce58"])
    axes[1, 1].imshow(categories, cmap=cmap, vmin=-0.5, vmax=4.5,
                      extent=extent, origin="upper", interpolation="nearest")
    axes[1, 1].set_title("D  Growth domain and held Carry identities")
    for ax in axes.flat:
        ax.set_xlabel("LP native x cell")
        ax.set_ylabel("LP native y cell")
        ax.set_aspect("equal")
    axes[0, 1].plot([4526], [1649], marker="o", ms=7, mec="black", mfc="white")
    axes[0, 1].annotate("Lone gate: 1 off target", xy=(4526, 1649), xytext=(4540, 1620),
                        fontsize=9, bbox=dict(facecolor="white", alpha=0.9, edgecolor="none"),
                        arrowprops=dict(arrowstyle="->", lw=0.9))
    fig.suptitle("LP verified Carry • tile 06_35 • five-step code-path smoke", fontsize=17, weight="bold", y=0.97)
    fig.text(0.5, 0.07,
             "Cyan = selected water • gold = protected island • D: gray = growth, green = bank. Mean native step 2.045 km.",
             ha="center", fontsize=9)
    fig.text(0.5, 0.05,
             "Six of seven smoke gates green; lone height target remains open. This is not final terrain or GIS acceptance.",
             ha="center", fontsize=9)
    fig.savefig(OUT / "LP_g53_v47_smoke_review.png", dpi=210, facecolor="white")
    plt.close(fig)
    print(json.dumps({"status": metadata["status"], "output": str(OUT),
                      "wet": metadata["wet_cells"], "island": metadata["island_cells"],
                      "domain": metadata["growth_domain_cells"]}))


if __name__ == "__main__":
    main()
