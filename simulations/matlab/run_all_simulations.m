%% run_all_simulations.m
% Master runner for the 77 GHz Automotive MIMO Radar Antenna Array project.
% Executes all four simulation scripts and exports figures to ../../figures/.

fprintf('Running 77 GHz Automotive MIMO Radar MATLAB Simulation Suite...\n\n');
run('sim_01_virtual_array_and_patterns.m');
run('sim_02_aperture_sweep_and_tapering.m');
run('sim_03_grating_lobes_failure.m');
run('sim_04_doa_fft_mvdr_music.m');
fprintf('\nAll simulations finished! Figures exported to figures/.\n');
