%% sim_01_virtual_array_and_patterns.m
% 77 GHz Automotive MIMO Radar: Virtual Aperture Synthesis & Radiation Patterns
% Physical: 3 TX (d_t = 2*lambda) x 4 RX (d_r = 0.5*lambda) -> 12-Element Virtual ULA
% Pure core MATLAB (no toolboxes required).

clear; clc; close all;

%% 1. System Parameters (77 GHz Automotive Radar)
fc = 77e9;                  % Carrier frequency (Hz)
c  = 3e8;                   % Speed of light (m/s)
lambda = c / fc;            % Wavelength (~3.896 mm)
k0 = 2 * pi / lambda;       % Wavenumber

% Physical element positions (in meters)
p_tx = [0, 2.0, 4.0] * lambda;            % 3 TX, spacing 2*lambda
p_rx = [0, 0.5, 1.0, 1.5] * lambda;       % 4 RX, spacing 0.5*lambda

% Virtual array positions: spatial convolution p_virt = {p_tx + p_rx}
p_virt = sort(reshape(p_tx.' + p_rx, 1, []));
N_v = length(p_virt);

fprintf('=== Sim 01: 77 GHz MIMO Virtual Aperture ===\n');
fprintf('Wavelength lambda       : %.3f mm\n', lambda * 1e3);
fprintf('Physical antennas       : %d TX + %d RX = %d total\n', length(p_tx), length(p_rx), length(p_tx)+length(p_rx));
fprintf('Virtual array elements  : %d (Aperture L_v = %.2f mm = %.1f lambda)\n', ...
    N_v, (max(p_virt)-min(p_virt))*1e3, (max(p_virt)-min(p_virt))/lambda);

%% 2. Compute Array Factors (Boresight & Steered to 20 deg)
theta_deg = linspace(-85, 85, 1701);
theta_rad = deg2rad(theta_deg);
u = sin(theta_rad);

calc_af_db = @(pos, steer_deg) max(20*log10(max(abs( ...
    mean(exp(1j * k0 * pos.' * (u - sin(deg2rad(steer_deg)))), 1)), 1e-4)), -45);

AF_tx   = calc_af_db(p_tx,   0);
AF_rx   = calc_af_db(p_rx,   0);
AF_virt = calc_af_db(p_virt, 0);
AF_steer = calc_af_db(p_virt, 20);

%% 3. Plot Cartesian Two-Way Pattern Multiplication & Steering
out_dir = fullfile(fileparts(mfilename('fullpath')), '..', '..', 'figures');
if ~exist(out_dir, 'dir'), mkdir(out_dir); end

fig1 = figure('Position', [100, 100, 960, 440], 'Color', 'w');
subplot(1, 2, 1);
plot(theta_deg, AF_tx, 'r--', 'LineWidth', 1.5); hold on;
plot(theta_deg, AF_rx, 'b:', 'LineWidth', 1.8);
plot(theta_deg, AF_virt, 'Color', [0.02 0.59 0.41], 'LineWidth', 2.2);
grid on; xlim([-85 85]); ylim([-45 2]);
xlabel('Azimuth Angle \theta (deg)');
ylabel('Normalized Array Factor (dB)');
title('Two-Way Pattern Multiplication (0^\circ)');
legend('TX AF (3 el, d=2\lambda)', 'RX AF (4 el, d=0.5\lambda)', 'Virtual AF (12 el)', 'Location', 'South');

subplot(1, 2, 2);
plot(theta_deg, AF_virt, 'Color', [0.02 0.59 0.41], 'LineWidth', 2.0); hold on;
plot(theta_deg, AF_steer, 'Color', [0.15 0.39 0.92], 'LineWidth', 2.2);
xline(20, 'k--', 'Steer 20^\circ');
grid on; xlim([-85 85]); ylim([-45 2]);
xlabel('Azimuth Angle \theta (deg)');
ylabel('Normalized Array Factor (dB)');
title('Virtual Array Electronic Beam Steering');
legend('Boresight (\theta_0 = 0^\circ)', 'Steered (\theta_0 = 20^\circ)', 'Location', 'South');

saveas(fig1, fullfile(out_dir, 'fig01_mimo_pattern_and_steering.png'));

%% 4. Polar Radiation Pattern Plot
fig2 = figure('Position', [150, 150, 560, 520], 'Color', 'w');
polarplot(theta_rad, AF_virt + 45, 'Color', [0.02 0.59 0.41], 'LineWidth', 2.0); hold on;
polarplot(theta_rad, AF_steer + 45, 'Color', [0.15 0.39 0.92], 'LineWidth', 2.0);
thetalim([-90 90]); rlim([0 45]);
rticks([5 15 25 35 45]); rticklabels({'-40 dB','-30 dB','-20 dB','-10 dB','0 dB'});
title('77 GHz 12-Element Virtual Array Polar Pattern');
legend('\theta_0 = 0^\circ', '\theta_0 = 20^\circ', 'Location', 'SouthOutside');
saveas(fig2, fullfile(out_dir, 'fig02_polar_radiation_pattern.png'));
fprintf('Saved fig01 and fig02 to %s\n', out_dir);
