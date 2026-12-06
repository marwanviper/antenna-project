# 77 GHz Automotive MIMO Radar Antenna Arrays
### Virtual Aperture Synthesis, Radiation Pattern Analysis, DoA Estimation & Generative Array Emulation

## Overview
This project investigates **77 GHz automotive Multiple-Input Multiple-Output (MIMO) radar antenna arrays** ($\lambda \approx 3.89\text{ mm}$) for Advanced Driver-Assistance Systems (ADAS) and autonomous driving perception. By transmitting mutually orthogonal waveforms across $M_t$ transmit (TX) antennas and demultiplexing echoes across $M_r$ receive (RX) antennas, a compact physical radar front-end synthesizes a virtual antenna array of up to $M_t \times M_r$ elements—dramatically improving angular resolution without scaling physical RF chain count, PCB area, or cost.

---

## Repository Structure
```text
antenna-project/
├── docs/paper/
│   ├── main.tex                                     # IEEE conference-format LaTeX paper (Overleaf-ready)
│   └── references.bib                               # BibTeX bibliography (10 references)
├── slides/
│   ├── 77_GHz_Automotive_MIMO_Radar_Presentation.pptx  # Final 19-slide IEEE academic presentation
│   └── notebooklm_slide_brief.md                    # Presentation outline & source brief
├── public_docs/
│   ├── 01_doa_overview.md                           # DoA estimation fundamentals & signal model
│   ├── 02_mimo_radar_overview.md                    # MIMO radar theory, virtual aperture & hardware context
│   └── 03_literature_review.md                      # 3-pillar literature review & synthesis matrix
├── simulations/
│   ├── matlab/                                      # Pure core MATLAB scripts (zero toolbox deps)
│   │   ├── run_all_simulations.m                    # Master runner script
│   │   ├── sim_01_virtual_array_and_patterns.m      # 3T4R virtual array, pattern multiplication & steering
│   │   ├── sim_02_aperture_sweep_and_tapering.m     # N_v scaling + Uniform vs. Dolph-Chebyshev vs. Hann
│   │   ├── sim_03_grating_lobes_failure.m           # d > lambda/2 grating lobes + 2D 4D-radar pattern
│   │   └── sim_04_doa_fft_mvdr_music.m              # FFT vs. MVDR vs. MUSIC + RMSE vs. CRLB
│   └── python/
│       ├── run_all_simulations.py                   # 1:1 Python/Matplotlib 300-DPI figure generator
│       └── generate_figures.py                      # Pure-Python vector SVG generator
├── figures/
│   ├── fig01_mimo_pattern_and_steering.png          # TX/RX/Virtual pattern multiplication & 20° steering
│   ├── fig02_polar_radiation_pattern.png            # 77 GHz 12-element virtual ULA polar pattern
│   ├── fig03_aperture_sweep_and_tapering.png        # Aperture scaling & Dolph-Chebyshev (-30 dB) tapering
│   ├── fig04_grating_lobes_and_2d_pattern.png       # Grating-lobe failure (d > λ/2) & 8×4 2D pattern
│   ├── fig05_doa_algorithms_and_rmse.png            # Bartlett/FFT vs. MVDR vs. MUSIC & RMSE vs. CRLB
│   ├── virtual_array_synthesis.svg                  # 3 TX × 4 RX → 12 virtual elements diagram
│   └── hardware/
│       ├── ti_mmwcas_12tx16rx_77ghz_pcb.png         # Real TI MMWCAS-RF-EVM 12T16R 77 GHz patch array PCB
│       └── ti_awr1843_3tx4rx_77ghz_module.png       # Real TI xWR1843BOOST 3T4R 77 GHz radar module
├── papers/                                          # Downloaded open-access reference PDFs & TI guides
├── references/papers.md                             # Curated reading list
└── .gitignore                                       # Excludes local planning_docs/ & temporary artifacts
```

> **Note:** Private working notes and scratch analysis live locally in `planning_docs/` (excluded via `.gitignore`).

---

## Key Simulation Results (77 GHz, $\lambda = 3.896\text{ mm}$)

| Experiment | Configuration | Quantitative Result |
|---|---|---|
| **Virtual Aperture Synthesis** | 3 TX ($d_t = 2\lambda$) × 4 RX ($d_r = 0.5\lambda$) | Synthesizes **12-element virtual ULA** ($L_v = 21.4\text{ mm}$) from 7 physical antennas; RX nulls at $\pm 30^\circ$ cancel TX grating lobes |
| **Aperture Scaling ($d = \lambda/2$)** | $N_v = 4 \to 12 \to 32 \to 64$ | 3 dB HPBW narrows from **$26.2^\circ \to 8.4^\circ \to 3.1^\circ \to 1.5^\circ$** |
| **Amplitude Tapering ($N_v = 16$)** | Uniform / **Dolph–Chebyshev** / Hann | Uniform: $6.3^\circ$ (-13.2 dB SLL) · **Chebyshev: $7.9^\circ$ (-30.0 dB SLL)** · Hann: $11.0^\circ$ (-31.5 dB SLL) |
| **Grating-Lobe Failure ($\theta_0 = 20^\circ$)** | $d = 0.50\lambda,\; 0.75\lambda,\; 1.20\lambda$ | Clean at $0.50\lambda$; grating lobe at $-82^\circ$ ($0.75\lambda$); ghost vehicle at **$-29^\circ$** ($1.20\lambda$) |
| **DoA Separation ($8^\circ$ & $14^\circ$, $N_v = 12$)** | Bartlett/FFT vs. MVDR vs. **MUSIC** | FFT merges both vehicles; **MUSIC** resolves both with **$0.064^\circ$ RMSE at 10 dB** and **$0.041^\circ$ at 15 dB** (tracking CRLB) |

---

## Running the Simulations

### MATLAB / GNU Octave
Open MATLAB in `simulations/matlab/` and run:
```matlab
run_all_simulations
```

### Python
```bash
python3 simulations/python/run_all_simulations.py
```

### Compiling the IEEE LaTeX Paper
Upload `docs/paper/main.tex`, `docs/paper/references.bib`, and `figures/` to **Overleaf**, or compile locally with TeX Live:
```bash
cd docs/paper && pdflatex main.tex && bibtex main && pdflatex main.tex && pdflatex main.tex
```

---

## Key References
All open-access reference papers and TI hardware guides are archived in [`papers/`](papers/) and synthesized in [`public_docs/03_literature_review.md`](public_docs/03_literature_review.md), spanning classical DoA tutorials (Salama, 2025), 77 GHz FMCW virtual arrays (Kurtoğlu & Rahman, 2025), 4D mmWave radar surveys (Han et al., 2024; Fan et al., 2024), single-snapshot failure-resilient sparse arrays (Zheng et al., 2024), neural snapshot emulation (Ahmed et al., 2021), and conditional-diffusion large-array emulation (Umra, Ahmed & Sezgin, 2026).
