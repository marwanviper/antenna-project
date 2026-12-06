%% sim_03_grating_lobes_failure.m
% Failure / Trade-off Case:
%   (A) Grating Lobe Formation when Element Spacing d > lambda/2 (Steered to 20 deg)
%   (B) 2D Azimuth-Elevation Radiation Pattern of a 4D Imaging MIMO Virtual Array (8x4)
% Pure core MATLAB (no toolboxes required).

clear; clc; close all;

fc = 77e9; c = 3e8; lambda = c / fc;
k0 = 2 * pi / lambda;
theta_deg = linspace(-85, 85, 1701);
u = sin(deg2rad(theta_deg));
steer_deg = 20;

out_dir = fullfile(fileparts(mfilename('fullpath')), '..', '..', 'figures');
if ~exist(out_dir, 'dir'), mkdir(out_dir); end

%% Part A: Grating Lobe Failure Case (N_v = 12, d = 0.5, 0.75, 1.2 lambda)
N = 12;
n = (0:N-1).';
d_factors = [0.5, 0.75, 1.2];
cols = {[0.02 0.59 0.41], [0.96 0.62 0.04], [0.86 0.15 0.15]};

fig = figure('Position', [100, 100, 1020, 440], 'Color', 'w');
subplot(1, 2, 1); hold on;
for idx = 1:length(d_factors)
    d = d_factors(idx) * lambda;
    af = abs(mean(exp(1j * k0 * n * d * (u - sin(deg2rad(steer_deg)))), 1));
    af_db = max(20*log10(max(af, 1e-4)), -40);
    plot(theta_deg, af_db, 'Color', cols{idx}, 'LineWidth', 1.9);
end
xline(steer_deg, 'k--', 'True Target (20^\circ)');
grid on; xlim([-85 85]); ylim([-40 2]);
xlabel('Azimuth Angle \theta (deg)');
ylabel('Normalized Array Factor (dB)');
title('Failure Case: Grating Lobes for d > \lambda/2');
legend('d = 0.50\lambda (Clean)', 'd = 0.75\lambda (1 Grating Lobe)', 'd = 1.20\lambda (Multiple Ghost Lobes)', 'Location', 'South');

%% Part B: 2D Azimuth-Elevation Virtual Array Pattern (8 Az x 4 El = 32 Virtual Elements)
az = linspace(-60, 60, 241);
el = linspace(-45, 45, 181);
[AZ, EL] = meshgrid(deg2rad(az), deg2rad(el));

% Steer to Az = 15 deg, El = -5 deg
u_x = cos(EL) .* sin(AZ) - cos(deg2rad(-5)) * sin(deg2rad(15));
u_z = sin(EL) - sin(deg2rad(-5));

AF_2D = zeros(size(AZ));
for nx = 0:7
    for nz = 0:3
        AF_2D = AF_2D + exp(1j * pi * (nx * u_x + nz * u_z));
    end
end
AF_2D_db = max(20*log10(max(abs(AF_2D) / 32, 1e-4)), -35);

subplot(1, 2, 2);
imagesc(az, el, AF_2D_db); axis xy;
colormap(jet); cb = colorbar; ylabel(cb, 'Normalized Gain (dB)');
caxis([-35 0]);
xlabel('Azimuth \theta (deg)');
ylabel('Elevation \phi (deg)');
title('4D Radar 2D Virtual Pattern (8\times4, Steered 15^\circ, -5^\circ)');

saveas(fig, fullfile(out_dir, 'fig04_grating_lobes_and_2d_pattern.png'));
fprintf('Saved fig04 to %s\n', out_dir);
