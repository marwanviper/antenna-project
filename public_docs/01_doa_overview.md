# Direction of Arrival (DoA) Estimation: Fundamentals and Aperture Limits

> *Draft Section — Background & Signal Model*

## 1. Motivation: Angular Perception in Automotive Radar
Millimeter-wave (mmWave) radar operating in the 76–81 GHz band is a cornerstone sensor for Advanced Driver-Assistance Systems (ADAS) and autonomous driving due to its all-weather resilience in fog, rain, and low-visibility conditions. While Frequency-Modulated Continuous-Wave (FMCW) waveforms provide high-precision range and radial velocity measurements via time-frequency processing, separating multiple road users—such as two vehicles traveling side-by-side in adjacent lanes or a pedestrian standing near a parked car—requires accurate **Direction of Arrival (DoA) estimation** in azimuth and elevation.

Unlike optical cameras or LiDAR, where fine angular resolution is achieved naturally through short wavelengths (nanometers to micrometers), a 77 GHz radar operates at a wavelength of $\lambda \approx 3.89\text{ mm}$. Consequently, achieving fine angular discrimination relies directly on the spatial extent—or **aperture**—of the antenna array.

## 2. Physical Intuition: Phase Progression Across an Array
Consider a far-field target reflecting a narrowband electromagnetic wave toward a Uniform Linear Array (ULA) of $N$ isotropic antenna elements spaced by distance $d$. Because the target is far from the radar, the arriving wavefront is locally planar. When the wavefront impinges at an angle $\theta$ relative to the array boresight, it travels an extra distance $n d \sin\theta$ to reach the $n$-th element compared to the reference element ($n = 0$).

This geometric path difference induces a deterministic inter-element phase shift:

$$\Delta\phi_n(\theta) = \frac{2\pi d}{\lambda} n \sin\theta, \quad n = 0, 1, \dots, N-1.$$

Estimating the target angle $\theta$ is therefore mathematically equivalent to estimating a **spatial frequency** across the antenna elements—directly analogous to estimating temporal frequency from time-series samples in digital signal processing. To prevent spatial aliasing (known as *grating lobes*, where distinct angles produce identical phase progressions), the inter-element spacing must satisfy the spatial Nyquist criterion $d \le \lambda/2$ ($\approx 1.95\text{ mm}$ at 77 GHz) for a full $\pm 90^\circ$ field of view.

## 3. Narrowband Array Signal Model
For $K$ far-field point targets located at angles $\boldsymbol{\theta} = [\theta_1, \dots, \theta_K]^T$, the $N \times 1$ complex baseband snapshot vector received at discrete time index $t$ is modeled as [1]:

$$\mathbf{x}(t) = \mathbf{A}(\boldsymbol{\theta})\mathbf{s}(t) + \mathbf{n}(t), \quad t = 1, \dots, T,$$

where $\mathbf{s}(t) \in \mathbb{C}^{K \times 1}$ denotes the vector of complex target echoes, $\mathbf{n}(t) \sim \mathcal{CN}(\mathbf{0}, \sigma_n^2 \mathbf{I}_N)$ represents additive white Gaussian noise, and $\mathbf{A}(\boldsymbol{\theta}) = [\mathbf{a}(\theta_1), \dots, \mathbf{a}(\theta_K)] \in \mathbb{C}^{N \times K}$ is the array manifold matrix composed of steering vectors:

$$\mathbf{a}(\theta) = \begin{bmatrix} 1, & e^{j\frac{2\pi d}{\lambda}\sin\theta}, & \dots, & e^{j\frac{2\pi d}{\lambda}(N-1)\sin\theta} \end{bmatrix}^T.$$

Assuming zero-mean, uncorrelated sources and independent noise, the spatial covariance matrix captures the second-order angular statistics of the scene:

$$\mathbf{R}_{xx} = \mathbb{E}\!\left[\mathbf{x}(t)\mathbf{x}^H(t)\right] = \mathbf{A}(\boldsymbol{\theta})\mathbf{R}_{ss}\mathbf{A}^H(\boldsymbol{\theta}) + \sigma_n^2 \mathbf{I}_N,$$

which is estimated in practice from $T$ snapshots as $\hat{\mathbf{R}}_{xx} = \frac{1}{T}\sum_{t=1}^{T}\mathbf{x}(t)\mathbf{x}^H(t)$.

## 4. Classical vs. Subspace DoA Estimation
DoA estimation algorithms broadly fall into two foundational families [1, 2]:

1. **Classical Beamforming (Bartlett / Spatial FFT):** Steers a matched filter across candidate angles via $P_{\text{Bartlett}}(\theta) = \mathbf{a}^H(\theta)\hat{\mathbf{R}}_{xx}\mathbf{a}(\theta) / N$. While computationally efficient and compatible with single-snapshot operation ($T = 1$), its angular resolution is strictly bounded by the **Rayleigh limit**, $\Delta\theta \approx \frac{\lambda}{(N-1)d\cos\theta}$.
2. **Subspace Super-Resolution (MUSIC and ESPRIT):** Exploits the eigendecomposition $\hat{\mathbf{R}}_{xx} = \mathbf{U}_s\boldsymbol{\Lambda}_s\mathbf{U}_s^H + \mathbf{U}_n\boldsymbol{\Lambda}_n\mathbf{U}_n^H$. In **MUSIC** (Multiple Signal Classification), orthogonality between true steering vectors and the noise subspace $\mathbf{U}_n$ yields sharp spectral peaks at the target angles:

$$P_{\text{MUSIC}}(\theta) = \frac{1}{\mathbf{a}^H(\theta)\mathbf{U}_n\mathbf{U}_n^H\mathbf{a}(\theta)}.$$

Similarly, **ESPRIT** exploits rotational invariance between shifted subarrays to recover target angles in closed form without an angular grid search.

![Classical Beamforming vs. MUSIC DoA Estimation](../figures/doa_fft_vs_music.svg)

*Figure 1: Normalized spatial spectra for a 12-element half-wavelength ULA observing two closely spaced vehicles at $8^\circ$ and $14^\circ$ (SNR = 15 dB). Classical Bartlett/FFT beamforming cannot resolve the two targets below its $\sim 9.5^\circ$ Rayleigh beamwidth, whereas MUSIC sharply separates both directions.*

## 5. The Physical Aperture Bottleneck
Although subspace methods surpass the Rayleigh limit under favorable SNR and snapshot conditions, fundamental estimation theory (the Cramér-Rao Bound) dictates that angular variance improves cubically with the number of array elements $N$ in a ULA. Furthermore, real-world automotive radar operates under severe snapshot scarcity, multipath coherence, and strict packaging constraints [3]. Directly scaling a physical receiver array to dozens of RF chains is cost- and space-prohibitive—motivating **MIMO virtual array synthesis** and **array emulation** techniques explored in subsequent sections.

---

## References
1. A. A. Salama, *"Direction of Arrival Estimation: A Tutorial Survey of Classical and Modern Methods,"* arXiv:2508.11675, 2025. [[Local PDF]](../papers/salama_2025_doa_tutorial_2508.11675.pdf)
2. E. Kurtoglu, *"Direction of Arrival Estimation with Virtual Antenna Array Using FMCW Radar Simulated Data,"* arXiv:2508.07513, 2025. [[Local PDF]](../papers/kurtoglu_2025_fmcw_mimo_doa_2508.07513.pdf)
3. R. Zheng, S. Sun, H. Liu, H. Chen, M. Soltanalian, and J. Li, *"Antenna Failure Resilience: Deep Learning-Enabled Robust DOA Estimation with Single Snapshot Sparse Arrays,"* arXiv:2405.02788, 2024. [[Local PDF]](../papers/zheng_2024_sparse_array_doa_2405.02788.pdf)
