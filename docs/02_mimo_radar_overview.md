# MIMO Radar: Virtual Aperture Synthesis, Radiation Patterns, and Hardware Context

> *Draft Section — MIMO Radar Principles & System Architecture*

## 1. Communications MIMO vs. MIMO Radar
While Multiple-Input Multiple-Output (MIMO) architectures are widely known in wireless communications (e.g., 5G and Wi-Fi) for increasing channel capacity via spatial multiplexing and diversity over rich multipath scattering channels, **colocated MIMO radar** repurposes multiple transmit ($M_t$) and receive ($M_r$) antennas for a fundamentally different objective: **maximizing angular resolution and spatial degrees of freedom** [1].

In a conventional phased array radar, all $M_t$ transmit antennas emit phase-shifted copies of a *single* coherent waveform to steer a narrow physical beam. By contrast, a colocated MIMO radar transmits $M_t$ **mutually orthogonal waveforms** (separated in time via TDM, Doppler via DDM, or code via CDM) [1, 2]. Because each receiver can demultiplex the echoes originating from every transmitter, the system synthesizes an enlarged **virtual antenna array** of up to $M_t \times M_r$ elements using only $M_t + M_r$ physical RF chains.

```mermaid
flowchart LR
    TX["M_t TX Antennas\n(Orthogonal Waveforms)"] -->|"77 GHz FMCW"| Scene["Far-Field Targets\n(θ₁, ..., θ_K)"]
    Scene -->|"Echoes"| RX["M_r RX Antennas\n(Matched Filter Bank)"]
    RX --> Virtual["Virtual Array Vector\nx_v ∈ ℂ^(M_t·M_r)"]
    Virtual --> DoA["DoA Estimation\n(FFT / MUSIC / Emulation)"]
```

## 2. Virtual Aperture Mathematics
Consider a colocated linear MIMO radar with transmit element positions $\{p_{\text{tx},m}\}_{m=0}^{M_t-1}$ and receive element positions $\{p_{\text{rx},n}\}_{n=0}^{M_r-1}$. For a far-field target at azimuth angle $\theta$, let $\mathbf{a}_t(\theta) \in \mathbb{C}^{M_t \times 1}$ and $\mathbf{a}_r(\theta) \in \mathbb{C}^{M_r \times 1}$ denote the transmit and receive steering vectors. After orthogonal waveform separation at the receiver, the vectorized baseband snapshot across all $M_t M_r$ virtual channels is expressed as [2, 3]:

$$\mathbf{x}_v(t) = \sum_{k=1}^{K} \beta_k(t)\,\mathbf{a}_v(\theta_k) + \mathbf{n}_v(t), \qquad \mathbf{a}_v(\theta) = \mathbf{a}_t(\theta) \otimes \mathbf{a}_r(\theta),$$

where $\otimes$ denotes the Kronecker product. Inspecting the phase of entry $(m,n)$ reveals that the effective virtual element positions are given by the **spatial convolution** of the physical transmit and receive geometries:

$$\mathcal{P}_{\text{virt}} = \left\{\, p_{\text{tx},m} + p_{\text{rx},n} \;\middle|\; 0 \le m < M_t,\; 0 \le n < M_r \,\right\}.$$

For example, choosing $M_t = 3$ transmitters spaced by $d_t = 2\lambda$ ($4 \cdot \lambda/2$) and $M_r = 4$ receivers spaced by $d_r = \lambda/2$ synthesizes a contiguous 12-element Uniform Linear Virtual Array (ULA) with half-wavelength spacing ($L_v = 5.5\lambda \approx 21.4\text{ mm}$ at 77 GHz), as illustrated in Figure 1.

![Virtual Array Synthesis](../figures/virtual_array_synthesis.svg)

*Figure 1: Synthesis of a 12-element virtual ULA from 3 physical TX and 4 physical RX antennas at 77 GHz ($\lambda \approx 3.89\text{ mm}$).*

## 3. Two-Way Radiation Pattern Analysis
From an antenna-theory perspective, the composite virtual array factor $AF_{\text{virtual}}(\theta)$ equals the product of the transmit and receive array factors:

$$AF_{\text{virtual}}(\theta) = AF_{\text{tx}}(\theta) \cdot AF_{\text{rx}}(\theta) = \left(\sum_{m=0}^{M_t-1} w_{t,m} e^{j\frac{2\pi}{\lambda} p_{\text{tx},m}\sin\theta}\right)\left(\sum_{n=0}^{M_r-1} w_{r,n} e^{j\frac{2\pi}{\lambda} p_{\text{rx},n}\sin\theta}\right).$$

Notably, although the sparse transmit spacing $d_t = 2\lambda$ produces grating lobes in $AF_{\text{tx}}(\theta)$ at $\theta = \pm 30^\circ$ and $\pm 90^\circ$, these angles coincide precisely with the pattern nulls of the 4-element receive array $AF_{\text{rx}}(\theta)$. Pattern multiplication cancels the grating lobes while preserving the narrow main lobe of the full 12-element virtual aperture (Figure 2).

![TX, RX, and Virtual Array Radiation Patterns](../figures/mimo_radiation_patterns.svg)

*Figure 2: Normalized array factors showing how two-way pattern multiplication cancels TX grating lobes to yield a sharp, unambiguous 12-element virtual beampattern.*

When physical layouts intentionally introduce gaps (sparse/nested arrays) to stretch the aperture further, or when redundant virtual channels overlap, advanced processing such as coarray compression and learned array emulation becomes essential to suppress sidelobes and recover high-resolution DoA estimates [3, 4].

## 4. Hardware Realizations and Cross-Domain Applications
Modern 77 GHz MIMO radars translate these principles into compact hardware using two primary antenna technologies [1]:
- **Printed Microstrip Patch Arrays:** Series-fed patch columns etched on low-loss PTFE/ceramic laminates (e.g., Rogers RO3003/RO4835), common in single-chip 3T4R corner radars and cascaded 12T16R boards (e.g., TI MMWCAS-RF-EVM), housed behind half-wavelength-matched dielectric radomes.
- **Waveguide & Antenna-in-Package (AiP) Architectures:** Metallized 3D slotted waveguides and Substrate Integrated Waveguides (SIW) reduce high-frequency feed losses in high-channel-count 4D imaging radars (e.g., 48T48R architectures), while AiP integrates radiating elements directly into the MMIC package for ultra-compact sensing.

Beyond automotive ADAS and autonomous vehicles, compact MIMO radar arrays are increasingly deployed across **aerospace** (UAV sense-and-avoid and lightweight SAR), **healthcare** (contactless vital-sign monitoring, privacy-preserving fall detection, and microwave imaging), **industrial automation** (AGVs and dusty/foggy factory environments), and **defense/maritime surveillance** (counter-UAS and tactical perimeter sensing).

---

## References
1. Z. Han, J. Wang, Z. Xu, et al., *"4D Millimeter-Wave Radar in Autonomous Driving: A Survey,"* arXiv:2306.04242, Apr. 2024. [[Local PDF]](../papers/han_2024_4d_mmwave_radar_survey_2306.04242.pdf)
2. E. Kurtoğlu and M. M. Rahman, *"Direction of Arrival Estimation with Virtual Antenna Array Using FMCW Radar Simulated Data,"* arXiv:2508.07513, Aug. 2025. [[Local PDF]](../papers/kurtoglu_2025_fmcw_mimo_doa_2508.07513.pdf)
3. A. M. Ahmed, U. S. K. P. M. Thanthrige, A. El Gamal, and A. Sezgin, *"Deep Learning for DOA Estimation in MIMO Radar Systems via Emulation of Large Antenna Arrays,"* arXiv:2007.13824, Mar. 2021. [[Local PDF]](../papers/dl_large_array_emulation_2007.13824.pdf)
4. A. Umra, A. M. Ahmed, and A. Sezgin, *"Generative Large-Array Emulation for DOA Estimation in MIMO Radar via Conditional Diffusion,"* arXiv:2609.30562, Sep. 2026. [[Local PDF]](../papers/umra_2026_generative_array_emulation_2609.30562.pdf)
