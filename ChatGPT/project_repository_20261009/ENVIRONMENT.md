# Observed execution environment

The approved project interpreter inspected during setup is Python313 (`C:/Users/Zakalwe/AppData/Local/Programs/Python/Python313/python.exe` on the author's machine), currently Python 3.13.9 on Windows. Git is configured with this interpreter for the repository guard; changing it is a deliberate local configuration step.

The [environment observation](<catalog/environment_observed.json>) records installed package versions matching static imports from main production scripts/patchers, plus the numba JIT backend. The [observed requirements](<catalog/requirements.observed.txt>) are an inventory, **not an instruction to install them automatically**.

Source includes historical, optional and ArcGIS-specific code. An unresolved static import is not proof that the current terrain pipeline needs that package. In particular `arcpy` belongs to its configured ArcGIS runtime; old `cv2` paths do not authorize reviving the superseded OpenCV erosion workflow. Resolve dependencies for the chosen producer closure and its provenance before running it. Source grouping excludes vendored code-store internals from the dependency observation.

Existing R73 provenance captures historical environments. Preserve those versions when reproducing old generations rather than assuming the observed current environment reproduces every past result. After a crash or interpreter change, check the interpreter, installed packages, JIT backend and a bounded relevant kernel before resuming expensive work. No package installation or upgrade was performed during repository setup.

Two additional, Git-ignored package locations exist inside the project. These are 7 November 2026 observations, not installation instructions:

- `ChatGPT/gis_conversion_pilot_20261002_v1/.venv` is a **Python 3.12.14** virtual environment. Its `pyvenv.cfg` names the Codex runtime interpreter under `~/.cache/codex-runtimes/` with `include-system-site-packages = true`. It belongs to the GIS pilot tools; it is not the project interpreter above.
- `ChatGPT/.python-packages` is a package directory dated 18 September 2026 containing numpy, scipy (including a `cp312` wheel) and opencv-headless. Its cp312 contents fit a Python 3.12 target install. No current producer, runner or test adds it to the import path; repository tools only list it in their skip sets. Treat it as historical runtime material. Do not use it as a dependency source for the 3.13 test or producer environment.

Git 2.56.0.windows.2 and Git LFS 3.8.0 were already installed. No GitHub authentication is configured by this setup. Shell scripts and Python scripts have differing path/launch assumptions; inspect the selected entry point before running it. Merely calling every script with `--help` can execute top-level model work, so the catalogue uses AST inspection instead.
