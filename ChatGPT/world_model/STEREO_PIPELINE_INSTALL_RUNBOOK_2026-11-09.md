# Stereo pipeline install runbook (SPOT-5 HRS route), 9 November 2026

**Status: install APPROVED by the author on 9 November** ("Approve install", answering "Approve installing a stereo pipeline to build DSMs from free SPOT-5 imagery?"). **INSTALLED the same day:** ASP 3.7.0 from the official checksum-verified Linux build (not conda), no sudo used; see `STEREO_PIPELINE_INSTALL_RECORD_2026-11-09.md` for what was installed, the deviations from section 3 below, and the verification. Step 1 (Ubuntu with the author's own account) was done by the author.

## 1. Why this route and what was checked (9 November)

- **Data exists and is free:** raw SPOT-5 HRS stereo pairs are distributed free (non-commercial) through the CNES SPOT World Heritage programme; the GEODES catalogue lists the collection as MUSCATE_Spirit_SPOT5_1A. These are level 1A scenes: radiometrically corrected, not orthorectified, with about 50 m initial geolocation, so every DSM must be co-registered to an independent reference (section 4).
- **Software:** Ames Stereo Pipeline (ASP, NASA, open source) has a documented SPOT-5 HRS workflow (sensor model for the HRS .bil plus metadata, stereo, point2dem). ASP runs on Linux and macOS; on Windows it runs inside WSL2, installed with conda using the channel order its documentation prescribes. MicMac (native Windows) is the alternative but has no comparably documented SPOT-5 HRS path, so ASP is chosen.
- **Licence of results:** SPOT World Heritage allows non-commercial use; derived DEMs must contain no imagery and be irreversibly decoupled from it. A DSM grid meets that; orthoimages and imagery-bearing products are not retained.
- **Expected quality:** published HRS DTM accuracy is about 10 m at 90 percent on slopes under 20 percent; effective support about 10-20 m. In the confidence scheme (`TOPOGRAPHIC_CONFIDENCE_WEIGHTING_2026-11-09.md`) these are DSM members with sigma_product about 5-10 m plus the vegetation tier, so they weigh far less than lidar and EarthDEM strips.

## 2. Host state (measured 9 November)

- WSL2 platform present (default version 2); **no Linux distribution installed**.
- `%USERPROFILE%\.wslconfig` already caps WSL at 12 GB memory, 4 processors, no swap. Keep it: it protects the host (64 GB RAM, 32 logical CPUs; the project's host-instability notes apply). Do not raise it without the author.
- C: has about 600 GB free; the ASP conda environment needs about 3-5 GB, and each processed HRS pair a few GB of intermediates (charged to the 50 GB retention audit cadence).

## 3. Install steps

1. **Author (one time):** in PowerShell run `wsl --install -d Ubuntu-24.04`, then launch Ubuntu once and create your own Linux username and password. A reboot may be requested. (This creates an account with a password, so it is the author's step.)
2. **Session (user-level inside Ubuntu, no admin rights on Windows needed):**
   - Install Miniforge in the Linux home directory (user-level conda; no system Python changes).
   - Create a dedicated environment following the current ASP installation page exactly: add the channels in the documented order (`conda-forge`, `usgs-astrogeology`, `nasa-ames-stereo-pipeline`), then install `stereo-pipeline` at the latest stable version, pinned (the documentation's current example pins 3.7.0). Record the exact version and the environment export file.
   - Verify: `stereo --version`, `point2dem --version`, `bundle_adjust --help`, and run ASP's own SPOT-5 example on one small pair. Record the outputs.
3. **Record the install** in the project's install record (R119-2 installs) with the version, environment file hash, and this runbook's name.

## 4. Per-footprint DSM procedure (for the production session, after discovery)

1. Search the SPOT World Heritage catalogue for HRS stereo pairs over the footprint plus its border window; prefer cloud-free, snow-free, low-sun-azimuth-difference pairs. Retain the search record, including failures.
2. `bundle_adjust` the pair; `stereo` with the SPOT-5 session; `point2dem` at 10-20 m with error output.
3. **Absolute registration:** `pc_align` the DSM to an independent reference: ICESat-2 ATL08/ATL06 points (open, NASA) where available, otherwise FABDEM or GLO-30 at coarse scale. Record the transform and residuals; the 50 m level-1A geolocation makes this mandatory.
4. Build the confidence layers (WorldCover tier, canopy correction, sigma grid) and mark the example per the confidence scheme.
5. Delete imagery-bearing intermediates after the DSM is accepted (licence and retention), keeping the DSM, logs and provenance.

## 5. Where it applies

Every DSM-route member in `TANDEMX_REPLACEMENT_SOURCING_2026-11-09.md` whose footprint has no EarthDEM public strips (Patagonia, Chile, Africa, Anatolia, Mongolia, the Altiplano, the Caribbean, Madagascar, the Pacific islands are the likely cases), and the same-footprint fallbacks for the high-risk lidar members.

## Sources

- SPOT World Heritage: https://spot.cnes.fr/en/spot-world-heritage-0 ; GEODES SPOT-5 L1A collection: https://geodes.cnes.fr/?p=9632
- ASP SPOT-5 example: https://stereopipeline.readthedocs.io/en/latest/examples/spot5.html
- ASP installation: https://stereopipeline.readthedocs.io/en/latest/installation.html
