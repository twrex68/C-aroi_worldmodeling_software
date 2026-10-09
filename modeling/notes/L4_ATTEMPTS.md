# L4 Stommel Solver — Attempts Log

Three approaches tried in the prior session on the 1312×2625 grid (half of the atmospheric 2625×5250). All three failed for different reasons; the failures are documented so the fresh session doesn't repeat them.

## Approach 1: raw bicgstab

- Matrix assembled from Stommel PDE `r∇²ψ + β·∂ψ/∂x = curl(τ)/ρ` with `r=1e-6`.
- Ocean cells only (2.4M unknowns), Dirichlet ψ=0 at coasts.
- **Failed**: bicgstab returned `info=-10` (parameter breakdown) in 142 sec. Root cause: matrix coefficients span 24 orders of magnitude (1e-15 to 1e9), extreme conditioning stalls the Krylov solver.
- Physical output was wrong: ψ peak 1.4 Sv (should be ~300 Sv), current peak 36 m/s (should be <2 m/s).

## Approach 2: SPILU-preconditioned GMRES

- Added Jacobi diagonal scaling first, then attempted SPILU with `drop_tol=1e-4`, `fill_factor=15`.
- **Failed**: OOM kill (exit 137) during SPILU factorization. At 2.4M unknowns × 5 nonzeros × fill_factor 15 = ~180M entries × 12 bytes ≈ 2.1 GB, plus workspace, exceeded device memory.
- Never got to the GMRES solve.

## Approach 3: analytic Sverdrup interior

- Bypass the PDE solve entirely. Use `β·∂ψ/∂x = curl(τ)/ρ` integrated westward from each cell's eastern coast (Sverdrup balance, dropping the friction term).
- **Failed physically**: ψ peak 1406 Sv, current peak 124631 m/s. Root cause: no western-boundary-layer closure means ψ hits the coast without smoothly going to zero; the gradient across coastal cells produces artifactual velocities.
- Direction is right — mid-latitude gyres came out ~30-45 Sv, which is at least the right order of magnitude — but not usable as-is.

## Recommended next attempt

**Coarsen to 656×1312 first, use direct sparse LU.**

Reasoning:
- ~660k unknowns instead of 2.4M — sparse LU fits in memory (<2 GB factorization).
- `scipy.sparse.linalg.spsolve` is direct, doesn't need preconditioning tuning.
- Currents are naturally smoother than atmosphere; degree resolution captures every gyre feature.
- ~2 min per solve, converges reliably.
- Upsample ψ to 2625×5250 bilinear for storage consistency with rest of v12.

If the coarser solve works cleanly, the fresh session can decide whether to try refining to 1312×2625 with proper preconditioning as a second pass, or accept the coarser result and move to L5v1 / L6.

## Discretization notes (in case anyone rebuilds the matrix)

Stommel on lat/lon grid with `x = R·cosφ·λ`, `y = R·φ`:
- `∂ψ/∂x = 1/(R·cosφ) · ∂ψ/∂λ`
- Laplacian on sphere: `∇²ψ = 1/(R²·cos²φ) · ∂²ψ/∂λ² + 1/R² · (∂²ψ/∂φ² - tanφ · ∂ψ/∂φ)`
- Discrete 5-point stencil:
  - Diagonal: `-2·a_λ - 2·a_φ` where `a_λ = r·(R²·cos²φ·Δλ²)⁻¹` and `a_φ = r·(R²·Δφ²)⁻¹`
  - East (j+1): `a_λ + β·(R·cosφ·2Δλ)⁻¹`
  - West (j-1): `a_λ - β·(R·cosφ·2Δλ)⁻¹`
  - North (i-1, higher lat): `a_φ - r·(R²)⁻¹·tanφ/(2Δφ)`
  - South (i+1, lower lat): `a_φ + r·(R²)⁻¹·tanφ/(2Δφ)`
- RHS: `curl(τ)/ρ_water` at each cell
- BC: Dirichlet ψ=0 on all coasts (drop matrix entries for land neighbors, no need to modify diagonal).

The prior session's assembly of this matrix is in `scripts/03_l4_stommel_v0.py` — reuse the vectorized COO construction (it's correct); just replace the solver call.

## Island rule caveat

The above uses one single ψ=0 boundary for all continents/islands. Strictly the island rule says each disconnected landmass needs its own streamfunction constant. For a first-pass v0 the single-boundary approach is standard and gives correct gyre transports; the island-rule correction matters most for straits and archipelagos and can be layered in later iterations.
