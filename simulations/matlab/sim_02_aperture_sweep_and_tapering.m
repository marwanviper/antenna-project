%% sim_02_aperture_sweep_and_tapering.m
% Parameter Sweep:
%   (A) Virtual Array Element Scaling: N_v = 4 -> 12 -> 32 -> 64 (HPBW narrowing)
%   (B) Amplitude Tapering Trade-off: Uniform vs. Hann vs. Chebyshev (-30 dB SLL)
% Pure core MATLAB (no toolboxes required).

clear; clc; close all;

fc = 77e9; c = 3e8; lambda = c / fc;
d = 0.5 * lambda; k0 = 2 * pi / lambda;
theta_deg = linspace(-60, 60, 2401);
u = sin(deg2rad(theta_deg));

out_dir = fullfile(fileparts(mfilename('fullpath')), '..', '..', 'figures');
if ~exist(out_dir, 'dir'), mkdir(out_dir); end

%% Part A: Element Count Scaling (N_v = 4, 12, 32, 64)
N_list = [4, 12, 32, 64];
colors = {[0.86 0.15 0.15], [0.96 0.62 0.04], [0.15 0.39 0.92], [0.02 0.59 0.41]};

fprintf('=== Sim 02: Aperture Scaling & Tapering ===\n');
fig = figure('Position', [100, 100, 1000, 440], 'Color', 'w');

subplot(1, 2, 1); hold on;
legA = cell(1, length(N_list));
for idx = 1:length(N_list)
    N = N_list(idx);
    n = (0:N-1).';
    af = abs(sum(exp(1j * k0 * n * d * u), 1)) / N;
    af_db = max(20*log10(max(af, 1e-4)), -45);
    % Measure 3-dB beamwidth (HPBW)
    above3 = theta_deg(af_db >= -3.0);
    hpbw = max(above3) - min(above3);
    fprintf('N_v = %2d | Aperture = %5.1f mm | HPBW = %5.2f deg\n', N, (N-1)*d*1e3, hpbw);
    plot(theta_deg, af_db, 'Color', colors{idx}, 'LineWidth', 1.9);
    legA{idx} = sprintf('N_v = %d (HPBW = %.1f^\\circ)', N, hpbw);
end
grid on; xlim([-45 45]); ylim([-45 2]);
xlabel('Azimuth Angle \theta (deg)');
ylabel('Normalized Array Factor (dB)');
title('Aperture Scaling: Virtual Elements N_v');
legend(legA, 'Location', 'South');

%% Part B: Amplitude Tapering on N_v = 16 Virtual ULA
N = 16;
n = (0:N-1).';

% 1. Uniform weights
w_unif = ones(N, 1);

% 2. Hann (Raised Cosine) taper
w_hann = 0.5 * (1 - cos(2*pi*n / (N-1)));

% 3. Dolph-Chebyshev weights (-30 dB SLL) computed via exact closed-form summation
R_lin = 10^(30/20);
M = N - 1;
x0 = cosh(acosh(R_lin) / M);
n_sym = (0:M) - M/2;
m_idx = (1:M).';
z_m = x0 * cos(pi * m_idx / N);
T_val = zeros(size(z_m));
for ii = 1:length(z_m)
    if abs(z_m(ii)) <= 1
        T_val(ii) = cos(M * acos(z_m(ii)));
    else
        T_val(ii) = cosh(M * acosh(abs(z_m(ii)))) * sign(z_m(ii))^M;
    end
end
w_cheb = ((R_lin + sum(T_val .* cos(2*pi * m_idx * n_sym / N), 1)) / N).';

calc_w_af = @(w) max(20*log10(max(abs((w.' / sum(w)) * exp(1j * k0 * n * d * u)), 1e-4)), -50);

af_u = calc_w_af(w_unif);
af_h = calc_w_af(w_hann);
af_c = calc_w_af(w_cheb);

subplot(1, 2, 2); hold on;
plot(theta_deg, af_u, 'Color', [0.86 0.15 0.15], 'LineWidth', 1.8);
plot(theta_deg, af_c, 'Color', [0.15 0.39 0.92], 'LineWidth', 2.0);
plot(theta_deg, af_h, 'Color', [0.02 0.59 0.41], 'LineWidth', 1.9, 'LineStyle', '--');
yline(-30, 'k:', '-30 dB SLL');
grid on; xlim([-55 55]); ylim([-50 2]);
xlabel('Azimuth Angle \theta (deg)');
ylabel('Normalized Array Factor (dB)');
title('Amplitude Tapering Trade-off (N_v = 16)');
legend('Uniform (SLL -13.2 dB)', 'Chebyshev (SLL -30.0 dB)', 'Hann (SLL -31.5 dB)', 'Location', 'South');

saveas(fig, fullfile(out_dir, 'fig03_aperture_sweep_and_tapering.png'));
fprintf('Saved fig03 to %s\n', out_dir);
