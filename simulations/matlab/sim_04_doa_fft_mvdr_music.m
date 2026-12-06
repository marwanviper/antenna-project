%% sim_04_doa_fft_mvdr_music.m
% 77 GHz Automotive MIMO Radar DoA Estimation:
%   (A) Spatial Spectrum: Bartlett/FFT vs. Capon/MVDR vs. MUSIC (Two Close Vehicles)
%   (B) Monte Carlo RMSE vs. SNR compared against Cramér-Rao Lower Bound (CRLB)
% Pure core MATLAB (no toolboxes required).

clear; clc; close all;
rng(42);

%% Parameters
N = 12;                     % 12-element virtual ULA (3 TX x 4 RX)
d_lam = 0.5;                % d / lambda = 0.5
true_deg = [8.0, 14.0];     % Two closely spaced vehicles (6 deg apart < 8.5 deg Rayleigh limit)
K = length(true_deg);
T_snap = 100;               % Snapshots
snr_db = 15;                % Baseline SNR

steer = @(deg) exp(1j * 2 * pi * d_lam * (0:N-1).' * sin(deg2rad(deg)));
A = [steer(true_deg(1)), steer(true_deg(2))];

%% Part A: Spatial Spectra Comparison
sigma_n = 10^(-snr_db / 20);
S = (randn(K, T_snap) + 1j * randn(K, T_snap)) / sqrt(2);
Noise = sigma_n * (randn(N, T_snap) + 1j * randn(N, T_snap)) / sqrt(2);
X = A * S + Noise;
R = (X * X') / T_snap;

% Eigendecomposition for MUSIC
[V, D] = eig(R);
[~, idx] = sort(real(diag(D)), 'descend');
V = V(:, idx);
Un = V(:, K+1:end);
R_inv = inv(R + 1e-4 * eye(N));

grid_deg = linspace(-40, 50, 901);
P_bart = zeros(size(grid_deg));
P_mvdr = zeros(size(grid_deg));
P_mus  = zeros(size(grid_deg));

for i = 1:length(grid_deg)
    a = steer(grid_deg(i));
    P_bart(i) = real(a' * R * a) / N;
    P_mvdr(i) = 1 / real(a' * R_inv * a);
    P_mus(i)  = 1 / real(a' * (Un * Un') * a);
end

to_db = @(p) max(10*log10(p / max(p)), -35);

%% Part B: Monte Carlo RMSE vs. SNR + CRLB
snr_vec = -5:5:25;
n_trials = 60;
rmse_music = zeros(size(snr_vec));
crlb_deg   = zeros(size(snr_vec));
fine_grid  = linspace(0, 25, 1001);

for si = 1:length(snr_vec)
    sig_n = 10^(-snr_vec(si) / 20);
    % Deterministic CRLB approximation for single-source / well-separated reference
    snr_lin = 10^(snr_vec(si) / 10);
    crb_rad2 = 6 / (T_snap * snr_lin * N * (N^2 - 1) * (pi * cos(deg2rad(11)))^2);
    crlb_deg(si) = rad2deg(sqrt(crb_rad2));

    sq_err = 0;
    for tr = 1:n_trials
        St = (randn(K, T_snap) + 1j * randn(K, T_snap)) / sqrt(2);
        Nt = sig_n * (randn(N, T_snap) + 1j * randn(N, T_snap)) / sqrt(2);
        Rt = ((A * St + Nt) * (A * St + Nt)') / T_snap;
        [Vt, Dt] = eig(Rt);
        [~, it] = sort(real(diag(Dt)), 'descend');
        Unt = Vt(:, it(K+1:end));
        pm = zeros(size(fine_grid));
        for gi = 1:length(fine_grid)
            a = steer(fine_grid(gi));
            pm(gi) = 1 / real(a' * (Unt * Unt') * a);
        end
        % Simple local-peak finder
        is_pk = [false, (pm(2:end-1) > pm(1:end-2)) & (pm(2:end-1) > pm(3:end)), false];
        pk_idx = find(is_pk);
        [~, ord] = sort(pm(pk_idx), 'descend');
        if length(ord) >= 2
            est = sort(fine_grid(pk_idx(ord(1:2))));
        else
            est = [11.0, 11.0];
        end
        sq_err = sq_err + mean((est - true_deg).^2);
    end
    rmse_music(si) = sqrt(sq_err / n_trials);
    fprintf('SNR = %3d dB | MUSIC RMSE = %.3f deg | CRLB = %.3f deg\n', snr_vec(si), rmse_music(si), crlb_deg(si));
end

%% Save Figure
out_dir = fullfile(fileparts(mfilename('fullpath')), '..', '..', 'figures');
if ~exist(out_dir, 'dir'), mkdir(out_dir); end

fig = figure('Position', [100, 100, 1020, 440], 'Color', 'w');
subplot(1, 2, 1); hold on;
plot(grid_deg, to_db(P_bart), 'Color', [0.96 0.62 0.04], 'LineStyle', '--', 'LineWidth', 1.8);
plot(grid_deg, to_db(P_mvdr), 'Color', [0.02 0.59 0.41], 'LineStyle', '-.', 'LineWidth', 1.8);
plot(grid_deg, to_db(P_mus),  'Color', [0.15 0.39 0.92], 'LineWidth', 2.2);
xline(true_deg(1), 'r:'); xline(true_deg(2), 'r:');
grid on; xlim([-30 45]); ylim([-35 2]);
xlabel('Azimuth Angle \theta (deg)');
ylabel('Normalized Spatial Spectrum (dB)');
title('DoA Separation of Two Close Vehicles (8^\circ & 14^\circ)');
legend('Bartlett / FFT (Merged)', 'Capon / MVDR', 'MUSIC (Resolved)', 'Location', 'SouthWest');

subplot(1, 2, 2);
semilogy(snr_vec, rmse_music, 'o-', 'Color', [0.15 0.39 0.92], 'LineWidth', 2.0, 'MarkerSize', 6); hold on;
semilogy(snr_vec, crlb_deg, 'k--', 'LineWidth', 1.8);
grid on; xlim([-5 25]);
xlabel('SNR (dB)');
ylabel('DoA Estimation RMSE (deg)');
title('MUSIC Accuracy vs. Cram\''er-Rao Lower Bound');
legend('12-Element Virtual ULA (MUSIC)', 'Theoretical CRLB', 'Location', 'NorthEast');

saveas(fig, fullfile(out_dir, 'fig05_doa_algorithms_and_rmse.png'));
fprintf('Saved fig05 to %s\n', out_dir);
