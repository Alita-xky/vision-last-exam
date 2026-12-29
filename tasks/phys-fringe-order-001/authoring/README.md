# Reproduction and uniqueness

Run `python3 authoring/generate.py` from the task root with NumPy and Pillow. The generator records one draw of the mirror commands before rendering. No settings were filtered by reconstruction error. The idealization assumes independent piston actuators, a plane reference, narrow spectral lines, spatially varying reflectance and bounded digitization noise. Facet boundaries are ideal. This tests absolute interferometric order recovery under a lost exposure log, without diffraction or mechanical drift.

The oracle uses only PNGs. For a pair of rail profiles in one series the fixed offset cancels. The sign of the difference must be that of a sinusoid at the carrier frequency, since modulation is positive. Differences exceeding 3 levels have certain sign. The oracle tests all candidate pairs against each carrier. A 2000-bin phase grid with half-bin slack in sine value cannot exclude a feasible phase because sine is 1-Lipschitz. Only five frames per wavelength can pair. Fix one as phase origin and test all 24 permutations of the other four against the joint sign constraints. One cyclic ordering survives per wavelength.

The five-step first harmonic removes the background. Its complex error is at most 2 × 1.5 = 3, before or after averaging carrier-corrected pixels. A vector of length at least 45 can thus rotate by at most asin(3/45). Subtracting the measured rail phase doubles this angular bound. The corresponding unit-circle chord is at most 2 × 3/45. Across five wavelengths the sum of squared chords must be at most 0.08889. Exhaustively checking the 10001 commands per facet yields worst winning score 4.58e-7 or less and minimum second score above 0.240. All 192 heights are unique. These are command values on a discrete grid, not rounded estimates of a continuous height.

## Blind trial

Codex (GPT-6), fresh context, web_search = 0. Only the prompt, PNGs and local tools were used. Network access was prohibited by instruction, without OS-level isolation. The returned JSON scored 1. Run `blind_solve.py` in a scratch copy of the assets directory to reproduce. The solver had no generator or reference. Both prompt-only and auxiliary-metadata-only controls use the empty array for the requested field and score 0. There are no auxiliary files. These controls check the schema and absence of defaults, not all conceivable guessing strategies.

### Solver's method

I averaged the 48 rail rows in each PNG, removed the mean, and correlated the result with each carrier exp(−2πi·8x/λ). The strongest response assigned five frames to each wavelength. Sorting by the argument of that response recovered the phase order up to a cyclic shift.

For each series I computed (2/5) Σ Iₖ exp(−2πik/5) pixelwise and removed the spatial carrier. I divided the mean complex value of each facet by the rail mean to cancel the unknown starting phase. I compared the resulting unit phasors to exp(4πih/λ) for all 10,001 allowed heights, minimizing summed squared complex distance across wavelengths.

The maximum absolute wrapped phase error was 0.000500 rad or less. The largest winning score was below 4.58 × 10⁻⁷ and the smallest runner-up exceeded 0.240. Given the recovered frame order, the detector error can perturb either mean phasor by at most 3 gray levels at amplitude ≥45. This bounds the true score by 5 × (2 × 3/45)² ≈ 0.089, excluding every runner-up.
