#!/usr/bin/env python3
"""
77 GHz Automotive MIMO Radar Antenna Array — Publication Figure Generator
1:1 Python/Matplotlib companion to simulations/matlab/run_all_simulations.m
Generates 300-DPI PNG figures in figures/ for the IEEE LaTeX paper and slides.
"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "figures"))
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10.5,
    "axes.titlesize": 11.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 10.5,
    "legend.fontsize": 9.0,
    "grid.alpha": 0.35,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

fc = 77e9
c = 3e8
lam = c / fc
k0 = 2.0 * np.pi / lam


def calc_af_db(pos, theta_deg, steer_deg=0.0, weights=None, floor_db=-45.0):
    u = np.sin(np.deg2rad(theta_deg))
    u0 = np.sin(np.deg2rad(steer_deg))
    if weights is None:
        w = np.ones(len(pos)) / len(pos)
    else:
        w = np.asarray(weights, dtype=float)
        w = w / np.sum(w)
    phase = np.exp(1j * k0 * np.outer(pos, u - u0))
    af = np.abs(w @ phase)
    return np.maximum(20.0 * np.log10(np.maximum(af, 1e-5)), floor_db)


def sim_01_patterns():
    p_tx = np.array([0.0, 2.0, 4.0]) * lam
    p_rx = np.array([0.0, 0.5, 1.0, 1.5]) * lam
    p_virt = np.sort((p_tx[:, None] + p_rx[None, :]).ravel())

    theta = np.linspace(-85, 85, 1701)
    af_tx = calc_af_db(p_tx, theta, 0.0)
    af_rx = calc_af_db(p_rx, theta, 0.0)
    af_virt = calc_af_db(p_virt, theta, 0.0)
    af_steer = calc_af_db(p_virt, theta, 20.0)

    # Fig 01: Cartesian two-way multiplication & steering
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2))
    ax1.plot(theta, af_tx, "r--", lw=1.5, label="TX AF (3 el, $d_t=2\\lambda$)")
    ax1.plot(theta, af_rx, "b:", lw=1.8, label="RX AF (4 el, $d_r=0.5\\lambda$)")
    ax1.plot(theta, af_virt, color="#059669", lw=2.3, label="Two-Way Virtual AF (12 el)")
    ax1.set_xlim(-85, 85); ax1.set_ylim(-45, 2)
    ax1.set_xlabel("Azimuth Angle $\\theta$ (deg)")
    ax1.set_ylabel("Normalized Array Factor (dB)")
    ax1.set_title("(a) Two-Way Pattern Multiplication ($0^\\circ$)")
    ax1.grid(True); ax1.legend(loc="lower center", framealpha=0.92)

    ax2.plot(theta, af_virt, color="#059669", lw=2.0, label="Boresight ($\\theta_0 = 0^\\circ$)")
    ax2.plot(theta, af_steer, color="#2563eb", lw=2.3, label="Steered ($\\theta_0 = 20^\\circ$)")
    ax2.axvline(20, color="k", ls="--", lw=1.1, alpha=0.7)
    ax2.text(22, -4, "$\\theta_0=20^\\circ$", fontsize=9)
    ax2.set_xlim(-85, 85); ax2.set_ylim(-45, 2)
    ax2.set_xlabel("Azimuth Angle $\\theta$ (deg)")
    ax2.set_ylabel("Normalized Array Factor (dB)")
    ax2.set_title("(b) 12-Element Virtual Array Electronic Steering")
    ax2.grid(True); ax2.legend(loc="lower center", framealpha=0.92)

    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "fig01_mimo_pattern_and_steering.png"))
    plt.close(fig)

    # Fig 02: Polar radiation pattern
    fig = plt.figure(figsize=(5.6, 4.8))
    ax = fig.add_subplot(111, projection="polar")
    th_rad = np.deg2rad(theta)
    ax.plot(th_rad, af_virt + 45, color="#059669", lw=2.1, label="Boresight ($\\theta_0 = 0^\\circ$)")
    ax.plot(th_rad, af_steer + 45, color="#2563eb", lw=2.1, label="Steered ($\\theta_0 = 20^\\circ$)")
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_thetamin(-90); ax.set_thetamax(90)
    ax.set_ylim(0, 45)
    ax.set_yticks([5, 15, 25, 35, 45])
    ax.set_yticklabels(["-40 dB", "-30 dB", "-20 dB", "-10 dB", "0 dB"], fontsize=8.5)
    ax.set_title("77 GHz 12-Element Virtual ULA Polar Radiation Pattern", pad=14)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.14), ncol=2)
    fig.savefig(os.path.join(OUT_DIR, "fig02_polar_radiation_pattern.png"))
    plt.close(fig)
    print("Sim 01 done: fig01, fig02")


def chebyshev_weights(N, sll_db=30.0):
    R = 10.0 ** (sll_db / 20.0)
    M = N - 1
    x0 = np.cosh(np.arccosh(R) / M)
    n = np.arange(N) - M / 2.0
    m = np.arange(1, N)
    z = x0 * np.cos(np.pi * m / N)
    T = np.where(np.abs(z) <= 1.0,
                 np.cos(M * np.arccos(np.clip(z, -1.0, 1.0))),
                 np.cosh(M * np.arccosh(np.maximum(np.abs(z), 1.0))) * np.sign(z) ** M)
    # Exact symmetric Dolph-Chebyshev inverse DFT
    w = (R + np.sum(T[:, None] * np.cos(2.0 * np.pi * m[:, None] * n[None, :] / N), axis=0)) / N
    return np.real(w)


def sim_02_sweep_and_tapering():
    d = 0.5 * lam
    theta = np.linspace(-60, 60, 2401)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2))
    N_list = [4, 12, 32, 64]
    cols = ["#dc2626", "#f59e0b", "#2563eb", "#059669"]
    print("=== Sim 02 HPBW Results ===")
    for N, col in zip(N_list, cols):
        pos = np.arange(N) * d
        af = calc_af_db(pos, theta, 0.0)
        above3 = theta[af >= -3.0]
        hpbw = above3[-1] - above3[0]
        print(f"  N_v = {N:2d} | L_v = {(N-1)*d*1e3:5.1f} mm | HPBW = {hpbw:5.2f} deg")
        ax1.plot(theta, af, color=col, lw=1.9, label=f"$N_v={N}$ (HPBW = {hpbw:.1f}$^\\circ$)")
    ax1.set_xlim(-45, 45); ax1.set_ylim(-45, 2)
    ax1.set_xlabel("Azimuth Angle $\\theta$ (deg)")
    ax1.set_ylabel("Normalized Array Factor (dB)")
    ax1.set_title("(a) Aperture Scaling: Virtual Elements $N_v$")
    ax1.grid(True); ax1.legend(loc="lower center", framealpha=0.92)

    N = 16
    pos = np.arange(N) * d
    w_u = np.ones(N)
    w_h = 0.5 * (1.0 - np.cos(2.0 * np.pi * np.arange(N) / (N - 1)))
    w_c = chebyshev_weights(N, 30.0)

    af_u = calc_af_db(pos, theta, 0.0, w_u, -50)
    af_c = calc_af_db(pos, theta, 0.0, w_c, -50)
    af_h = calc_af_db(pos, theta, 0.0, w_h, -50)

    for name, af in [("Uniform", af_u), ("Chebyshev -30dB", af_c), ("Hann", af_h)]:
        a3 = theta[af >= -3.0]
        print(f"  Taper {name:16s} | HPBW = {a3[-1]-a3[0]:.2f} deg")

    ax2.plot(theta, af_u, color="#dc2626", lw=1.8, label="Uniform (SLL -13.2 dB)")
    ax2.plot(theta, af_c, color="#2563eb", lw=2.1, label="Chebyshev (SLL -30.0 dB)")
    ax2.plot(theta, af_h, color="#059669", lw=1.9, ls="--", label="Hann (SLL -31.5 dB)")
    ax2.axhline(-30, color="k", ls=":", lw=1.0)
    ax2.set_xlim(-55, 55); ax2.set_ylim(-50, 2)
    ax2.set_xlabel("Azimuth Angle $\\theta$ (deg)")
    ax2.set_ylabel("Normalized Array Factor (dB)")
    ax2.set_title("(b) Amplitude Tapering Trade-off ($N_v = 16$)")
    ax2.grid(True); ax2.legend(loc="lower center", framealpha=0.92)

    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "fig03_aperture_sweep_and_tapering.png"))
    plt.close(fig)
    print("Sim 02 done: fig03")


def sim_03_grating_and_2d():
    theta = np.linspace(-85, 85, 1701)
    N = 12
    steer_deg = 20.0

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.2))
    configs = [
        (0.50, "#059669", "$d = 0.50\\lambda$ (Clean, No Grating Lobes)"),
        (0.75, "#f59e0b", "$d = 0.75\\lambda$ (Grating Lobe at $-82^\\circ$)"),
        (1.20, "#dc2626", "$d = 1.20\\lambda$ (Ghost Vehicles at $-29^\\circ$)"),
    ]
    for df, col, lbl in configs:
        pos = np.arange(N) * df * lam
        af = calc_af_db(pos, theta, steer_deg, floor_db=-40)
        ax1.plot(theta, af, color=col, lw=1.9, label=lbl)
    ax1.axvline(steer_deg, color="k", ls="--", lw=1.1)
    ax1.set_xlim(-85, 85); ax1.set_ylim(-40, 2)
    ax1.set_xlabel("Azimuth Angle $\\theta$ (deg)")
    ax1.set_ylabel("Normalized Array Factor (dB)")
    ax1.set_title("(a) Failure Case: Grating Lobes ($d > \\lambda/2$)")
    ax1.grid(True); ax1.legend(loc="lower center", fontsize=8.3, framealpha=0.92)

    # 2D Azimuth-Elevation Virtual Pattern (8 Az x 4 El = 32 virtual elements)
    az = np.linspace(-60, 60, 241)
    el = np.linspace(-45, 45, 181)
    AZ, EL = np.meshgrid(np.deg2rad(az), np.deg2rad(el))
    u_x = np.cos(EL) * np.sin(AZ) - np.cos(np.deg2rad(-5)) * np.sin(np.deg2rad(15))
    u_z = np.sin(EL) - np.sin(np.deg2rad(-5))
    af2d = np.zeros_like(AZ, dtype=complex)
    for nx in range(8):
        for nz in range(4):
            af2d += np.exp(1j * np.pi * (nx * u_x + nz * u_z))
    af2d_db = np.maximum(20.0 * np.log10(np.maximum(np.abs(af2d) / 32.0, 1e-4)), -35.0)

    im = ax2.imshow(af2d_db, extent=[az[0], az[-1], el[0], el[-1]], origin="lower",
                    aspect="auto", cmap="turbo", vmin=-35, vmax=0)
    cb = fig.colorbar(im, ax=ax2)
    cb.set_label("Normalized Gain (dB)")
    ax2.plot(15, -5, "w+", markersize=10, mew=2)
    ax2.set_xlabel("Azimuth $\\theta$ (deg)")
    ax2.set_ylabel("Elevation $\\phi$ (deg)")
    ax2.set_title("(b) 4D Radar 2D Virtual Pattern ($8\\times 4$, Steered $15^\\circ,-5^\\circ$)")

    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "fig04_grating_lobes_and_2d_pattern.png"))
    plt.close(fig)
    print("Sim 03 done: fig04")


def sim_04_doa():
    rng = np.random.default_rng(42)
    N = 12
    d_lam = 0.5
    true_deg = np.array([8.0, 14.0])
    K = len(true_deg)
    T_snap = 100
    snr_db = 15.0

    def steer(deg):
        return np.exp(1j * 2.0 * np.pi * d_lam * np.arange(N)[:, None] * np.sin(np.deg2rad(deg))[None, :])

    A = steer(true_deg)
    sigma_n = 10.0 ** (-snr_db / 20.0)
    S = (rng.standard_normal((K, T_snap)) + 1j * rng.standard_normal((K, T_snap))) / np.sqrt(2)
    Noise = sigma_n * (rng.standard_normal((N, T_snap)) + 1j * rng.standard_normal((N, T_snap))) / np.sqrt(2)
    X = A @ S + Noise
    R = (X @ X.conj().T) / T_snap

    eigvals, eigvecs = np.linalg.eigh(R)
    Un = eigvecs[:, :N - K]
    R_inv = np.linalg.inv(R + 1e-4 * np.eye(N))

    grid = np.linspace(-30, 45, 751)
    Ag = steer(grid)
    p_bart = np.real(np.sum(Ag.conj() * (R @ Ag), axis=0)) / N
    p_mvdr = 1.0 / np.real(np.sum(Ag.conj() * (R_inv @ Ag), axis=0))
    p_mus = 1.0 / np.real(np.sum(np.abs(Un.conj().T @ Ag) ** 2, axis=0))

    to_db = lambda p: np.maximum(10.0 * np.log10(p / np.max(p)), -35.0)

    # Monte Carlo RMSE vs SNR
    snr_vec = np.arange(-5, 30, 5)
    n_trials = 80
    rmse_music = []
    crlb_deg = []
    fine_grid = np.linspace(0, 25, 1001)
    Af = steer(fine_grid)

    print("=== Sim 04 DoA RMSE vs SNR ===")
    for snr in snr_vec:
        sig_n = 10.0 ** (-snr / 20.0)
        snr_lin = 10.0 ** (snr / 10.0)
        crb_rad2 = 6.0 / (T_snap * snr_lin * N * (N**2 - 1) * (np.pi * np.cos(np.deg2rad(11.0)))**2)
        crlb_deg.append(np.rad2deg(np.sqrt(crb_rad2)))

        sq_err = 0.0
        for _ in range(n_trials):
            St = (rng.standard_normal((K, T_snap)) + 1j * rng.standard_normal((K, T_snap))) / np.sqrt(2)
            Nt = sig_n * (rng.standard_normal((N, T_snap)) + 1j * rng.standard_normal((N, T_snap))) / np.sqrt(2)
            Xt = A @ St + Nt
            Rt = (Xt @ Xt.conj().T) / T_snap
            _, vt = np.linalg.eigh(Rt)
            Unt = vt[:, :N - K]
            pm = 1.0 / np.real(np.sum(np.abs(Unt.conj().T @ Af) ** 2, axis=0))
            pk_idx = np.where((pm[1:-1] > pm[:-2]) & (pm[1:-1] > pm[2:]))[0] + 1
            if len(pk_idx) >= 2:
                top2 = pk_idx[np.argsort(pm[pk_idx])[-2:]]
                est = np.sort(fine_grid[top2])
            else:
                est = np.array([11.0, 11.0])
            sq_err += np.mean((est - true_deg) ** 2)
        rm = np.sqrt(sq_err / n_trials)
        rmse_music.append(rm)
        print(f"  SNR = {snr:3d} dB | MUSIC RMSE = {rm:.3f} deg | CRLB = {crlb_deg[-1]:.3f} deg")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2))
    ax1.plot(grid, to_db(p_bart), color="#f59e0b", ls="--", lw=1.9, label="Bartlett / FFT (Merged)")
    ax1.plot(grid, to_db(p_mvdr), color="#059669", ls="-.", lw=1.9, label="Capon / MVDR")
    ax1.plot(grid, to_db(p_mus), color="#2563eb", lw=2.2, label="MUSIC (Resolved)")
    ax1.axvline(true_deg[0], color="#dc2626", ls=":", lw=1.3)
    ax1.axvline(true_deg[1], color="#dc2626", ls=":", lw=1.3)
    ax1.set_xlim(-30, 45); ax1.set_ylim(-35, 2)
    ax1.set_xlabel("Azimuth Angle $\\theta$ (deg)")
    ax1.set_ylabel("Normalized Spatial Spectrum (dB)")
    ax1.set_title("(a) DoA Separation of Two Vehicles ($8^\\circ$ & $14^\\circ$)")
    ax1.grid(True); ax1.legend(loc="lower left", framealpha=0.92)

    ax2.semilogy(snr_vec, rmse_music, "o-", color="#2563eb", lw=2.1, ms=6, label="12-El Virtual ULA (MUSIC)")
    ax2.semilogy(snr_vec, crlb_deg, "k--", lw=1.8, label="Theoretical CRLB")
    ax2.set_xlim(-5, 25)
    ax2.set_xlabel("SNR (dB)")
    ax2.set_ylabel("DoA Estimation RMSE (deg)")
    ax2.set_title("(b) MUSIC Accuracy vs. Cramér–Rao Bound")
    ax2.grid(True, which="both"); ax2.legend(loc="upper right", framealpha=0.92)

    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "fig05_doa_algorithms_and_rmse.png"))
    plt.close(fig)
    print("Sim 04 done: fig05")


if __name__ == "__main__":
    sim_01_patterns()
    sim_02_sweep_and_tapering()
    sim_03_grating_and_2d()
    sim_04_doa()
