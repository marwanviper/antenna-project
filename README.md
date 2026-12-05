# 77 GHz Automotive MIMO Radar Antenna Array
### Virtual Aperture Synthesis & Direction-of-Arrival (DoA) Estimation for Autonomous Driving

## Overview
This project investigates **77 GHz automotive Multiple-Input Multiple-Output (MIMO) radar antenna arrays**—a core perception sensor in modern ADAS and autonomous driving systems. By transmitting orthogonal waveforms across $N_t$ transmit (TX) antennas and receiving on $N_r$ receive (RX) antennas, a compact physical radar front-end synthesizes a larger **virtual antenna array** of up to $N_t \times N_r$ elements, dramatically improving angular resolution without increasing physical aperture size or RF hardware cost.

## Project Goals
1. **Analytical Modeling:** Formulate the virtual array geometry, array factor, steering vector, and 2D radiation/beam pattern at $f_c = 77\text{ GHz}$ ($\lambda \approx 3.89\text{ mm}$).
2. **DoA Estimation & Target Separation:** Compare classical FFT beamforming against super-resolution subspace estimation (e.g., MUSIC) for resolving closely spaced vehicles in azimuth.
3. **Design Trade-off Analysis:** Evaluate beamwidth vs. sidelobe level, element count scaling, and failure cases such as grating lobes when element spacing exceeds $d > \lambda/2$.

## Repository Structure
```text
antenna-project/
├── simulations/
│   ├── python/       # NumPy/SciPy/Matplotlib analytical & DoA simulation scripts
│   └── matlab/       # MATLAB scripts (optional / cross-verification)
├── figures/          # Exported beam patterns, virtual array layouts, and DoA plots
├── slides/           # 4-slide review pitch & final presentation decks
├── docs/             # Final technical report, equations, and block diagrams
├── references/       # Curated papers and bibliography
├── .gitignore        # Ignores local planning_docs/ and temporary artifacts
└── README.md
```

> **Note:** Local planning notes and working analysis live in `planning_docs/` (excluded via `.gitignore` so only clean project deliverables are tracked in Git).

## Planned Core Simulations
- **Plot 1 — Baseline:** Virtual array geometry and radiation pattern / array factor steering the main lobe to a target azimuth angle.
- **Plot 2 — Parameter Sweep:** Angular resolution and sidelobe scaling across virtual aperture sizes (e.g., $N_t \times N_r$ scaling) and amplitude tapering (Uniform vs. Taylor/Chebyshev) + FFT vs. MUSIC DoA comparison separating two close vehicles.
- **Plot 3 — Failure / Trade-off Case:** Grating lobe formation when virtual element spacing violates $d \le \lambda/2$, causing angular ambiguity.

## Key References
See [references/papers.md](references/papers.md) for the curated reading list of recent 2024–2026 IEEE and arXiv papers on 77 GHz automotive MIMO radar, virtual apertures, and DoA estimation.
