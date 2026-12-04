function out = simulate_glider(P, E, mode)
% SIMULATE_GLIDER  One glider trajectory. mode = 'straight' or 'compensated'.
%   Same loop as py src/glider_rl/env.py step (lines 261-307) + dynamics.py step (lines 85-101):
%   each control step (i) the heading changes by at most max_turn towards the desired heading,
%   (ii) the position is advanced by dt with RK2 midpoint (substeps), (iii) energy += step_energy,
%   (iv) stop on goal (distance <= goal_r), leaving the domain, or max_steps.
%   'straight'    : desired heading = bearing to the goal (py baselines.py straight_line_policy)
%   'compensated' : desired heading = crab_heading from the LOCAL current (py baselines.py
%                   make_compensated_policy, legacy-energy branch).
%   Initial heading = bearing to the goal (py env.py line 212).
p = P.start;  h = atan2(P.goal(2)-p(2), P.goal(1)-p(1));
traj = p;  t = 0;  energy = 0;  path = 0;  reason = 'timeout';
for k = 1:P.max_steps
    d = P.goal - p;   d = d / max(norm(d), 1e-9);
    if strcmp(mode, 'compensated')
        [u, v] = eddy_field(p(1), p(2), E, P.drift);
        want = crab_heading([u v], d, P.V);
    else
        want = atan2(d(2), d(1));
    end
    dh = mod(want - h + pi, 2*pi) - pi;          % wrap to [-pi, pi)
    dh = max(-P.max_turn, min(P.max_turn, dh));  % turn-rate limit
    h  = mod(h + dh + pi, 2*pi) - pi;
    hs = P.dt / P.substeps;  q = p;              % RK2 (midpoint) over dt
    for j = 1:P.substeps
        [u, v] = eddy_field(q(1), q(2), E, P.drift);
        k1 = P.V*[cos(h) sin(h)] + [u v];
        m  = q + 0.5*hs*k1;
        [u, v] = eddy_field(m(1), m(2), E, P.drift);
        q  = q + hs*(P.V*[cos(h) sin(h)] + [u v]);
    end
    path   = path + norm(q - p);
    p      = q;   t = t + P.dt;
    energy = energy + (P.e_hotel + P.e_turn*abs(dh)/pi) * P.dt;
    traj(end+1, :) = p;                           %#ok<AGROW>
    if norm(P.goal - p) <= P.goal_r,                reason = 'success';        break; end
    if any(p < 0) || any(p > P.L),                  reason = 'out_of_domain';  break; end
end
out.traj = traj;  out.time_s = t;  out.energy_J = energy;  out.path_m = path;
out.steps = size(traj,1) - 1;  out.reason = reason;  out.success = strcmp(reason, 'success');
end
