#!/usr/bin/env python3
"""
Generate publication-quality vector SVG figures for 77 GHz Automotive MIMO Radar:
1. figures/virtual_array_synthesis.svg  - Physical TX/RX to Virtual Array (3x4 -> 12)
2. figures/mimo_radiation_patterns.svg  - TX, RX, and Two-Way Virtual Array Beampatterns
3. figures/doa_fft_vs_music.svg         - Classical Bartlett/FFT vs. MUSIC DoA Estimation
Zero external dependencies (uses Python standard library only).
"""

import cmath
import math
import os
import random

OUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "figures"))
os.makedirs(OUT_DIR, exist_ok=True)


def linspace(start, stop, num):
    if num == 1:
        return [start]
    step = (stop - start) / (num - 1)
    return [start + i * step for i in range(num)]


def array_factor_db(positions_lambda, angles_deg, steer_deg=0.0):
    """Compute normalized array factor magnitude in dB for element positions (in lambda)."""
    N = len(positions_lambda)
    sin_s = math.sin(math.radians(steer_deg))
    vals = []
    for deg in angles_deg:
        sin_t = math.sin(math.radians(deg))
        s = sum(cmath.exp(1j * 2.0 * math.pi * p * (sin_t - sin_s)) for p in positions_lambda)
        mag = abs(s) / N
        db = 20.0 * math.log10(max(mag, 1e-4))
        vals.append(max(db, -45.0))
    return vals


def jacobi_eigen_hermitian(A, max_iter=150, tol=1e-10):
    """
    Compute eigenvalues and eigenvectors of an n x n Hermitian matrix A
    by converting to a 2n x 2n real symmetric matrix and running Jacobi rotations.
    Returns (eigenvalues_sorted_desc, eigenvectors_cols_complex).
    """
    n = len(A)
    # Build 2n x 2n real symmetric matrix: [[Re(A), -Im(A)], [Im(A), Re(A)]]
    m = 2 * n
    M = [[0.0] * m for _ in range(m)]
    for i in range(n):
        for j in range(n):
            M[i][j] = A[i][j].real
            M[i][j + n] = -A[i][j].imag
            M[i + n][j] = A[i][j].imag
            M[i + n][j + n] = A[i][j].real

    V = [[1.0 if i == j else 0.0 for j in range(m)] for i in range(m)]

    for _ in range(max_iter * m):
        # Find largest off-diagonal element
        max_val = 0.0
        p, q = 0, 1
        for i in range(m):
            for j in range(i + 1, m):
                v = abs(M[i][j])
                if v > max_val:
                    max_val = v
                    p, q = i, j
        if max_val < tol:
            break
        if abs(M[p][p] - M[q][q]) < 1e-15:
            theta = math.pi / 4.0
        else:
            theta = 0.5 * math.atan2(2.0 * M[p][q], M[q][q] - M[p][p])
        c = math.cos(theta)
        s = math.sin(theta)

        app, aqq, apq = M[p][p], M[q][q], M[p][q]
        M[p][p] = c * c * app - 2.0 * s * c * apq + s * s * aqq
        M[q][q] = s * s * app + 2.0 * s * c * apq + c * c * aqq
        M[p][q] = 0.0
        M[q][p] = 0.0

        for k in range(m):
            if k != p and k != q:
                akp, akq = M[k][p], M[k][q]
                M[k][p] = c * akp - s * akq
                M[p][k] = M[k][p]
                M[k][q] = s * akp + c * akq
                M[q][k] = M[k][q]

        for k in range(m):
            vkp, vkq = V[k][p], V[k][q]
            V[k][p] = c * vkp - s * vkq
            V[k][q] = s * vkp + c * vkq

    # Extract complex eigenpairs (each real eigenvalue appears with multiplicity 2)
    pairs = [(M[i][i], i) for i in range(m)]
    pairs.sort(key=lambda x: x[0], reverse=True)

    # Deduplicate paired eigenvectors by picking every 2nd or orthogonalizing
    eigvals = []
    eigvecs = []
    for val, col in pairs:
        vec = [complex(V[i][col], V[i + n][col]) for i in range(n)]
        # Gram-Schmidt against already accepted complex eigenvectors
        for u in eigvecs:
            proj = sum(u[k].conjugate() * vec[k] for k in range(n))
            vec = [vec[k] - proj * u[k] for k in range(n)]
        norm = math.sqrt(sum(abs(x) ** 2 for x in vec))
        if norm > 1e-3:
            vec = [x / norm for x in vec]
            eigvals.append(val)
            eigvecs.append(vec)
            if len(eigvals) == n:
                break

    return eigvals, eigvecs


def generate_virtual_array_svg():
    """Figure 1: Physical 3-TX, 4-RX MIMO Array -> 12-Element Virtual ULA."""
    W, H = 860, 390
    tx_pos = [0.0, 2.0, 4.0]          # in lambda (spacing = 4 * lambda/2 = 2 lambda)
    rx_pos = [0.0, 0.5, 1.0, 1.5]     # in lambda (spacing = lambda/2)
    virt_pos = sorted([t + r for t in tx_pos for r in rx_pos])  # 0.0 to 5.5 in 0.5 steps

    x0, x1 = 150, 790
    max_lam = 5.5

    def map_x(lam):
        return x0 + (lam / max_lam) * (x1 - x0)

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<style>',
        '  text { font-family: "Segoe UI", Arial, sans-serif; fill: #1f2937; }',
        '  .title { font-size: 16px; font-weight: 700; }',
        '  .subtitle { font-size: 12px; fill: #4b5563; }',
        '  .label { font-size: 13px; font-weight: 600; }',
        '  .small { font-size: 11px; fill: #4b5563; }',
        '  .axis { stroke: #9ca3af; stroke-width: 1.5; stroke-dasharray: 4 4; }',
        '</style>',
        f'<rect width="{W}" height="{H}" fill="#ffffff" rx="8"/>',
        '<text x="430" y="30" text-anchor="middle" class="title">77 GHz MIMO Radar Virtual Aperture Synthesis (3 TX × 4 RX → 12 Virtual Elements)</text>',
        '<text x="430" y="50" text-anchor="middle" class="subtitle">Spatial Convolution: p_virt = { p_tx,m + p_rx,n }  |  λ = 3.89 mm, λ/2 = 1.95 mm</text>',
    ]

    # Row 1: Physical TX
    y_tx = 110
    lines.append(f'<text x="24" y="{y_tx + 5}" class="label" fill="#dc2626">Physical TX (M_t = 3)</text>')
    lines.append(f'<text x="24" y="{y_tx + 22}" class="small">Spacing d_t = 2λ (4·λ/2)</text>')
    lines.append(f'<line x1="{x0 - 20}" y1="{y_tx}" x2="{x1 + 20}" y2="{y_tx}" class="axis"/>')
    for i, p in enumerate(tx_pos):
        cx = map_x(p)
        lines.append(f'<polygon points="{cx},{y_tx-12} {cx-11},{y_tx+10} {cx+11},{y_tx+10}" fill="#ef4444" stroke="#991b1b" stroke-width="1.5"/>')
        lines.append(f'<text x="{cx}" y="{y_tx - 18}" text-anchor="middle" class="small">TX{i+1} ({p:.1f}λ)</text>')

    # Row 2: Physical RX
    y_rx = 195
    lines.append(f'<text x="24" y="{y_rx + 5}" class="label" fill="#2563eb">Physical RX (M_r = 4)</text>')
    lines.append(f'<text x="24" y="{y_rx + 22}" class="small">Spacing d_r = 0.5λ</text>')
    lines.append(f'<line x1="{x0 - 20}" y1="{y_rx}" x2="{x1 + 20}" y2="{y_rx}" class="axis"/>')
    for i, p in enumerate(rx_pos):
        cx = map_x(p)
        lines.append(f'<rect x="{cx-9}" y="{y_rx-9}" width="18" height="18" rx="3" fill="#3b82f6" stroke="#1d4ed8" stroke-width="1.5"/>')
        lines.append(f'<text x="{cx}" y="{y_rx - 15}" text-anchor="middle" class="small">RX{i+1}</text>')

    # Divider / Convolution Arrow
    lines.append('<line x1="140" y1="242" x2="810" y2="242" stroke="#e5e7eb" stroke-width="1.5"/>')
    lines.append('<text x="475" y="260" text-anchor="middle" class="small" font-weight="600">⬇  Orthogonal Waveform Separation (TDM / DDM / CDM)  ⬇</text>')

    # Row 3: Virtual Array
    y_v = 310
    lines.append(f'<text x="24" y="{y_v + 5}" class="label" fill="#059669">Virtual ULA (N_v = 12)</text>')
    lines.append(f'<text x="24" y="{y_v + 22}" class="small">Aperture L_v = 5.5λ (21.4 mm)</text>')
    lines.append(f'<line x1="{x0 - 20}" y1="{y_v}" x2="{x1 + 20}" y2="{y_v}" class="axis"/>')

    colors = ["#10b981", "#059669", "#047857"]
    for idx, p in enumerate(virt_pos):
        tx_idx = idx // 4
        cx = map_x(p)
        lines.append(f'<circle cx="{cx}" cy="{y_v}" r="8.5" fill="{colors[tx_idx]}" stroke="#064e3b" stroke-width="1.5"/>')
        lines.append(f'<text x="{cx}" y="{y_v + 23}" text-anchor="middle" class="small">v{idx+1}</text>')

    # Brackets showing which TX generated which virtual sub-group
    for tx_idx in range(3):
        gx0 = map_x(tx_idx * 2.0) - 10
        gx1 = map_x(tx_idx * 2.0 + 1.5) + 10
        lines.append(f'<path d="M {gx0} {y_v-14} L {gx0} {y_v-22} L {gx1} {y_v-22} L {gx1} {y_v-14}" fill="none" stroke="{colors[tx_idx]}" stroke-width="1.5"/>')
        lines.append(f'<text x="{(gx0+gx1)/2}" y="{y_v-27}" text-anchor="middle" class="small">TX{tx_idx+1} × RX1..4</text>')

    lines.append('<text x="475" y="366" text-anchor="middle" class="small">Only 7 physical antennas (3 TX + 4 RX) achieve the angular resolution of a 12-element physical phased array.</text>')
    lines.append('</svg>')

    out_path = os.path.join(OUT_DIR, "virtual_array_synthesis.svg")
    with open(out_path, "w") as f:
        f.write("\n".join(lines))
    print("Wrote", out_path)


def make_line_plot_svg(filename, title, subtitle, xlabel, ylabel, x_vals, series_list,
                       x_min, x_max, y_min, y_max, x_ticks, y_ticks, vlines=None):
    """Generic clean SVG line plot generator."""
    W, H = 860, 460
    ml, mr, mt, mb = 75, 35, 68, 62
    pw = W - ml - mr
    ph = H - mt - mb

    def mx(x):
        return ml + (x - x_min) / (x_max - x_min) * pw

    def my(y):
        return mt + (y_max - y) / (y_max - y_min) * ph

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<style>',
        '  text { font-family: "Segoe UI", Arial, sans-serif; fill: #1f2937; }',
        '  .title { font-size: 16px; font-weight: 700; }',
        '  .subtitle { font-size: 12px; fill: #4b5563; }',
        '  .axlabel { font-size: 13px; font-weight: 600; }',
        '  .tick { font-size: 11px; fill: #4b5563; }',
        '  .grid { stroke: #e5e7eb; stroke-width: 1; }',
        '  .border { stroke: #374151; stroke-width: 1.4; fill: none; }',
        '</style>',
        f'<rect width="{W}" height="{H}" fill="#ffffff" rx="8"/>',
        f'<text x="{W/2}" y="28" text-anchor="middle" class="title">{title}</text>',
        f'<text x="{W/2}" y="48" text-anchor="middle" class="subtitle">{subtitle}</text>',
    ]

    # Grid & Ticks
    for xt in x_ticks:
        px = mx(xt)
        lines.append(f'<line x1="{px:.1f}" y1="{mt}" x2="{px:.1f}" y2="{mt+ph}" class="grid"/>')
        lines.append(f'<text x="{px:.1f}" y="{mt+ph+18}" text-anchor="middle" class="tick">{xt}°</text>')
    for yt in y_ticks:
        py = my(yt)
        lines.append(f'<line x1="{ml}" y1="{py:.1f}" x2="{ml+pw}" y2="{py:.1f}" class="grid"/>')
        lines.append(f'<text x="{ml-10}" y="{py+4:.1f}" text-anchor="end" class="tick">{yt}</text>')

    # Optional vertical reference lines
    if vlines:
        for vx, vlabel, vcolor in vlines:
            px = mx(vx)
            lines.append(f'<line x1="{px:.1f}" y1="{mt}" x2="{px:.1f}" y2="{mt+ph}" stroke="{vcolor}" stroke-width="1.5" stroke-dasharray="5 4"/>')
            lines.append(f'<text x="{px+4:.1f}" y="{mt+16}" class="tick" fill="{vcolor}" font-weight="600">{vlabel}</text>')

    # Clip path for plot region
    lines.append(f'<defs><clipPath id="plotClip"><rect x="{ml}" y="{mt}" width="{pw}" height="{ph}"/></clipPath></defs>')

    # Plot curves
    lines.append('<g clip-path="url(#plotClip)">')
    for s in series_list:
        pts = " ".join(f"{mx(x):.1f},{my(y):.1f}" for x, y in zip(x_vals, s["y"]))
        dash = f' stroke-dasharray="{s["dash"]}"' if s.get("dash") else ""
        lines.append(
            f'<polyline fill="none" stroke="{s["color"]}" stroke-width="{s.get("width", 2.2)}"{dash} points="{pts}"/>'
        )
    lines.append('</g>')

    # Border & Axis Labels
    lines.append(f'<rect x="{ml}" y="{mt}" width="{pw}" height="{ph}" class="border"/>')
    lines.append(f'<text x="{ml + pw/2}" y="{H - 16}" text-anchor="middle" class="axlabel">{xlabel}</text>')
    lines.append(f'<text x="22" y="{mt + ph/2}" text-anchor="middle" class="axlabel" transform="rotate(-90 22 {mt + ph/2})">{ylabel}</text>')

    # Legend box (top-right inside plot)
    lx = ml + pw - 275
    ly = mt + 12
    lh = 18 + 22 * len(series_list)
    lines.append(f'<rect x="{lx}" y="{ly}" width="263" height="{lh}" fill="#ffffff" fill-opacity="0.92" stroke="#d1d5db" rx="5"/>')
    for i, s in enumerate(series_list):
        ry = ly + 20 + i * 22
        dash = f' stroke-dasharray="{s["dash"]}"' if s.get("dash") else ""
        lines.append(f'<line x1="{lx+12}" y1="{ry-4}" x2="{lx+38}" y2="{ry-4}" stroke="{s["color"]}" stroke-width="{s.get("width", 2.2)}"{dash}/>')
        lines.append(f'<text x="{lx+46}" y="{ry}" class="tick">{s["label"]}</text>')

    lines.append('</svg>')
    out_path = os.path.join(OUT_DIR, filename)
    with open(out_path, "w") as f:
        f.write("\n".join(lines))
    print("Wrote", out_path)


def generate_radiation_patterns_svg():
    """Figure 2: TX, RX, and Two-Way Virtual Array Beampatterns."""
    angles = linspace(-85.0, 85.0, 681)
    tx_pos = [0.0, 2.0, 4.0]
    rx_pos = [0.0, 0.5, 1.0, 1.5]
    virt_pos = sorted([t + r for t in tx_pos for r in rx_pos])

    af_tx = array_factor_db(tx_pos, angles, steer_deg=0.0)
    af_rx = array_factor_db(rx_pos, angles, steer_deg=0.0)
    af_virt = array_factor_db(virt_pos, angles, steer_deg=0.0)

    make_line_plot_svg(
        filename="mimo_radiation_patterns.svg",
        title="MIMO Radar Pattern Multiplication: TX, RX, and Two-Way Virtual Beampatterns",
        subtitle="3 TX (d_t = 2λ) × 4 RX (d_r = 0.5λ) → 12-Element Virtual ULA  |  RX nulls cancel TX grating lobes",
        xlabel="Azimuth Angle θ (degrees)",
        ylabel="Normalized Array Factor (dB)",
        x_vals=angles,
        series_list=[
            {"label": "TX Array Factor (3 el, d = 2λ)", "y": af_tx, "color": "#ef4444", "dash": "6 4", "width": 1.8},
            {"label": "RX Array Factor (4 el, d = 0.5λ)", "y": af_rx, "color": "#3b82f6", "dash": "3 3", "width": 1.8},
            {"label": "Two-Way Virtual AF (12 el, d = 0.5λ)", "y": af_virt, "color": "#059669", "width": 2.6},
        ],
        x_min=-85, x_max=85, y_min=-45, y_max=2,
        x_ticks=[-80, -60, -40, -20, 0, 20, 40, 60, 80],
        y_ticks=[-40, -30, -20, -10, 0],
    )


def generate_doa_comparison_svg():
    """Figure 3: Classical Bartlett/FFT Beamforming vs. MUSIC separating two close vehicles."""
    random.seed(42)
    N = 12
    d_lam = 0.5
    true_angles = [8.0, 14.0]  # Two close vehicles separated by 6 deg (< 9.5 deg Rayleigh limit)
    K_snap = 100
    snr_db = 15.0
    sigma_n = 10.0 ** (-snr_db / 20.0)

    def steer(deg):
        s = math.sin(math.radians(deg))
        return [cmath.exp(1j * 2.0 * math.pi * d_lam * n * s) for n in range(N)]

    A_true = [steer(ang) for ang in true_angles]

    # Generate snapshots and sample covariance matrix R = (1/K) X X^H
    R = [[0j] * N for _ in range(N)]
    for _ in range(K_snap):
        # Uncorrelated QPSK/Gaussian source symbols
        s = [complex(random.gauss(0, 1 / math.sqrt(2)), random.gauss(0, 1 / math.sqrt(2))) for _ in true_angles]
        x = [0j] * N
        for n in range(N):
            sig = sum(A_true[k][n] * s[k] for k in range(len(true_angles)))
            noise = complex(random.gauss(0, sigma_n / math.sqrt(2)), random.gauss(0, sigma_n / math.sqrt(2)))
            x[n] = sig + noise
        for i in range(N):
            for j in range(N):
                R[i][j] += x[i] * x[j].conjugate()
    for i in range(N):
        for j in range(N):
            R[i][j] /= K_snap

    # Eigendecomposition of R
    _, eigvecs = jacobi_eigen_hermitian(R)
    # Noise subspace: columns 2..N-1
    En = eigvecs[len(true_angles):]

    angles = linspace(-40.0, 50.0, 361)
    p_bartlett = []
    p_music = []

    for deg in angles:
        a = steer(deg)
        # Bartlett: a^H R a
        Ra = [sum(R[i][j] * a[j] for j in range(N)) for i in range(N)]
        pb = sum(a[i].conjugate() * Ra[i] for i in range(N)).real
        p_bartlett.append(max(pb, 1e-12))

        # MUSIC: 1 / ||En^H a||^2
        denom = 0.0
        for u in En:
            ip = sum(u[i].conjugate() * a[i] for i in range(N))
            denom += (ip.real ** 2 + ip.imag ** 2)
        p_music.append(1.0 / max(denom, 1e-12))

    # Normalize to 0 dB peak
    max_b = max(p_bartlett)
    max_m = max(p_music)
    db_bartlett = [max(10.0 * math.log10(v / max_b), -35.0) for v in p_bartlett]
    db_music = [max(10.0 * math.log10(v / max_m), -35.0) for v in p_music]

    make_line_plot_svg(
        filename="doa_fft_vs_music.svg",
        title="DoA Spatial Spectrum: Classical Beamforming (FFT) vs. MUSIC (12-Element Virtual ULA)",
        subtitle="Two closely spaced vehicles at θ₁ = 8° and θ₂ = 14° (Δθ = 6°, below ~9.5° Rayleigh limit) | SNR = 15 dB",
        xlabel="Azimuth Angle θ (degrees)",
        ylabel="Normalized Spatial Pseudospectrum (dB)",
        x_vals=angles,
        series_list=[
            {"label": "Bartlett / FFT Beamforming (Unresolved)", "y": db_bartlett, "color": "#f59e0b", "dash": "6 3", "width": 2.2},
            {"label": "MUSIC Subspace Spectrum (Resolved)", "y": db_music, "color": "#2563eb", "width": 2.5},
        ],
        x_min=-40, x_max=50, y_min=-35, y_max=2,
        x_ticks=[-40, -30, -20, -10, 0, 10, 20, 30, 40, 50],
        y_ticks=[-30, -20, -10, 0],
        vlines=[(8.0, "8°", "#dc2626"), (14.0, "14°", "#dc2626")],
    )


if __name__ == "__main__":
    generate_virtual_array_svg()
    generate_radiation_patterns_svg()
    generate_doa_comparison_svg()
