% GLIDER_SIM  Minimal 2-D glider-in-eddies simulation (companion to the Python project).
%   Run from this folder:   glider_sim        (Octave:  octave glider_sim.m)
%   1. builds the hand-set eddy current field (glider_params, eddy_field),
%   2. checks numerically that it is divergence-free and that u,v = d(psi)/dy, -d(psi)/dx,
%   3. flies the glider twice (straight-line heading vs current-compensated heading),
%   4. prints time / path length / energy proxy, writes results/summary.csv, results/field_check.csv and the trajectory CSVs,
%   5. draws two figures and saves results/trajectory.png and results/energy_vs_time.png.
%   Only core functions are used (no toolboxes, no Simulink).
clear; clc;
[P, E] = glider_params();
outdir = 'results';  if ~exist(outdir, 'dir'), mkdir(outdir); end

% ---- 2. verify the field (same test as tests/test_fields_dynamics.py lines 48-65) ----
[X, Y] = meshgrid(linspace(0, P.L, 51));         % 1 km grid
h = 1;                                            % finite-difference step [m]
[u, v]   = eddy_field(X, Y, E, P.drift);
[~, ~, pyp] = eddy_field(X, Y + h, E, P.drift);  [~, ~, pym] = eddy_field(X, Y - h, E, P.drift);
[~, ~, pxp] = eddy_field(X + h, Y, E, P.drift);  [~, ~, pxm] = eddy_field(X - h, Y, E, P.drift);
[up, ~] = eddy_field(X + h, Y, E, P.drift);      [um, ~] = eddy_field(X - h, Y, E, P.drift);
[~, vp] = eddy_field(X, Y + h, E, P.drift);      [~, vm] = eddy_field(X, Y - h, E, P.drift);
scale   = max(max(abs(u(:))), max(abs(v(:))));
err_u   = max(abs(u(:) - ((pyp(:) - pym(:)) / (2*h))));   % u  =  dpsi/dy
err_v   = max(abs(v(:) + ((pxp(:) - pxm(:)) / (2*h))));   % v  = -dpsi/dx
div     = ((up - um) + (vp - vm)) / (2*h);                % du/dx + dv/dy
fprintf('Field check: max|u-dpsi/dy| = %.2e, max|v+dpsi/dx| = %.2e m/s, max|div| = %.2e 1/s\n', ...
        err_u, err_v, max(abs(div(:))));
fprintf('             speed max = %.3f m/s; |div| / (speed/1 km) = %.2e  (Python test needs < 1e-6)\n', ...
        scale, max(abs(div(:))) / (scale / 1000));

% ---- 3. two flights --------------------------------------------------------------------
modes = {'straight', 'compensated'};
for i = 1:2
    R(i) = simulate_glider(P, E, modes{i});
end

% ---- 4. printed summary + CSV --------------------------------------------------------------
fprintf('\n%-12s %-9s %6s %10s %10s %11s\n', 'heading law', 'result', 'steps', 'time [h]', 'path [km]', 'energy [kJ]');
for i = 1:2
    fprintf('%-12s %-9s %6d %10.2f %10.2f %11.2f\n', modes{i}, R(i).reason, R(i).steps, ...
            R(i).time_s/3600, R(i).path_m/1000, R(i).energy_J/1000);
end
fprintf('(start-goal distance %.2f km; at 0.3 m/s in still water: %.2f h)\n', ...
        norm(P.goal - P.start)/1000, norm(P.goal - P.start)/P.V/3600);
for i = 1:2
    tr = R(i).traj;
    dlmwrite(fullfile(outdir, ['trajectory_' modes{i} '.csv']), tr, 'precision', '%.3f');
end
% machine-readable results: read by deliverables/build_final_report.py, build_final_deck.py (and the older build_report.py, build_deck.py)
fid = fopen(fullfile(outdir, 'summary.csv'), 'w');
fprintf(fid, 'heading_law,result,steps,time_h,path_km,energy_kJ\n');
for i = 1:2
    fprintf(fid, '%s,%s,%d,%.2f,%.2f,%.2f\n', modes{i}, R(i).reason, R(i).steps, ...
            R(i).time_s/3600, R(i).path_m/1000, R(i).energy_J/1000);
end
fclose(fid);
fid = fopen(fullfile(outdir, 'field_check.csv'), 'w');
fprintf(fid, 'max_err_u_mps,max_err_v_mps,max_div_per_s,speed_max_mps,rel_div\n');
fprintf(fid, '%.2e,%.2e,%.2e,%.3f,%.2e\n', err_u, err_v, max(abs(div(:))), scale, max(abs(div(:))) / (scale / 1000));
fclose(fid);

% ---- 5. figures ----------------------------------------------------------------------------
if exist('OCTAVE_VERSION', 'builtin'), more off; end
try
    fig1 = figure('visible', 'off');
    [Xg, Yg] = meshgrid(linspace(0, P.L, 101));
    [ug, vg, pg] = eddy_field(Xg, Yg, E, P.drift);
    contourf(Xg/1000, Yg/1000, hypot(ug, vg), 20, 'LineStyle', 'none');  hold on; colorbar;
    q = 5;                                                   % thin the arrows
    quiver(Xg(1:q:end,1:q:end)/1000, Yg(1:q:end,1:q:end)/1000, ug(1:q:end,1:q:end), vg(1:q:end,1:q:end), 1.2, 'k');
    col = {'r', 'b'};
    for i = 1:2
        hp(i) = plot(R(i).traj(:,1)/1000, R(i).traj(:,2)/1000, col{i}, 'LineWidth', 2);
    end
    hp(3) = plot(P.start(1)/1000, P.start(2)/1000, 'ko', 'MarkerFaceColor', 'g', 'MarkerSize', 9);
    hp(4) = plot(P.goal(1)/1000, P.goal(2)/1000, 'kp', 'MarkerFaceColor', 'y', 'MarkerSize', 12);
    axis equal; axis([0 P.L/1000 0 P.L/1000]);
    xlabel('x [km]'); ylabel('y [km]');
    title('Glider paths over the current speed [m/s] (arrows = current)');
    legend(hp, {'straight-line heading', 'current-compensated heading', 'start', 'goal'}, 'Location', 'southeast');
    print(fig1, fullfile(outdir, 'trajectory.png'), '-dpng', '-r150');

    fig2 = figure('visible', 'off');
    for i = 1:2
        tt = (0:R(i).steps) * P.dt / 3600;
        dist = sqrt((R(i).traj(:,1) - P.goal(1)).^2 + (R(i).traj(:,2) - P.goal(2)).^2) / 1000;
        plot(tt, dist, col{i}, 'LineWidth', 2); hold on;
    end
    xlabel('time [h]'); ylabel('distance to goal [km]'); grid on;
    legend({'straight-line heading', 'current-compensated heading'});
    title('Distance to goal vs time');
    print(fig2, fullfile(outdir, 'distance_vs_time.png'), '-dpng', '-r150');
    fprintf('\nSaved results/trajectory.png and results/distance_vs_time.png\n');
catch err
    fprintf('\nPlotting skipped (no usable graphics here): %s\n', err.message);
end
