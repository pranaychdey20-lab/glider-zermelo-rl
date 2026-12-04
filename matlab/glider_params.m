function [P, E] = glider_params()
% GLIDER_PARAMS  All numbers of the MATLAB/Octave companion, in one place.
%   P = scalar parameters, E = the hand-chosen Gaussian eddies.
%   Every value is copied from the Python project; the source is named per line.
%   (configs/default.yaml = "cfg", src/glider_rl/... = "py"; line numbers as of this commit.)

% ---- domain (configs/default.yaml, section domain:) --------------------------------
P.L        = 50000;    % square domain side [m]            cfg line 7  domain.size_m
P.margin   = 3000;     % start/goal margin [m]             cfg line 8  domain.margin_m
P.goal_r   = 1000;     % goal radius [m]                   cfg line 11 domain.goal_radius_m

% ---- glider (configs/default.yaml, section glider:) --------------------------------
P.V        = 0.3;      % speed through water [m/s]         cfg line 14 glider.speed_mps
P.dt       = 600;      % control step [s]                  cfg line 15 glider.dt_s
P.max_steps = 400;     % episode length limit              cfg line 16 glider.max_steps
P.max_turn = 30*pi/180;% max heading change per step [rad] cfg line 17 glider.max_turn_deg
P.substeps = 2;        % RK2 sub-steps per control step    cfg line 19 glider.substeps
                       % (RK2 midpoint = cfg line 18 glider.integrator: rk2;
                       %  py src/glider_rl/dynamics.py lines 55-70, function integrate)

% ---- energy PROXY (configs/default.yaml, section energy:, the "legacy" model) ------
P.e_hotel  = 0.5;      % constant hotel load [W]           cfg line 22 energy.e_hotel_w
P.e_turn   = 5.0;      % extra W for a 180 deg turn/step   cfg line 23 energy.e_turn_w
                       % e_step = (e_hotel + e_turn*|dh|/pi)*dt  [J]
                       % py src/glider_rl/dynamics.py lines 73-76, function step_energy.
                       % This is the project's ASSUMED legacy proxy, NOT the buoyancy-pump model.

% ---- start and goal (hand-chosen; see rules in py src/glider_rl/fields.py 271-283) --
% Rules: both inside [margin, L-margin]; distance within [20 km, 35 km]
% (cfg lines 9-10 domain.min_start_goal_m / max_start_goal_m).
P.start    = [8000, 10000];    % hand-chosen (the Python code draws these from a seed)
P.goal     = [36000, 30000];   % hand-chosen; |goal-start| = 34.4 km, inside 20-35 km

% ---- weak uniform drift (py src/glider_rl/fields.py lines 232-237 make_drift) ------
% Python draws a random magnitude in [0, 0.05] m/s (cfg line 48 fields.drift_max_mps).
P.drift    = [0.02, -0.01];    % hand-chosen, |drift| = 0.022 m/s <= 0.05

% ---- eddies (py src/glider_rl/fields.py class GaussianEddies, lines 54-87) ---------
% Python draws 3-6 eddies (cfg lines 50-51), radius 5-12 km (lines 52-53), peak swirl
% speed 0.1-0.5 m/s (lines 54-55), random spin +-1, centres anywhere in
% [-0.1 L, 1.1 L] (py fields.py lines 195-196).  Here: 4 eddies chosen by hand,
% each inside those ranges, so the figure is the same on every machine (MATLAB's and
% Octave's random streams differ from numpy's, so we do not draw random maps).
% HOW CHOSEN (honest note): a quick random search over 4-eddy layouts inside the ranges,
% keeping one where BOTH heading laws reach the goal and the compensated one is clearly
% faster. It is an illustration of the physics, not a statistic; the Python evaluation
% (200 maps per split, bootstrap CIs) is the real comparison.
E.xc   = [22000, 13000, 43000, 37000];   % centres x [m]
E.yc   = [10000, 29000, 27000, 48000];   % centres y [m]
E.R    = [10000,  7000, 12000,  6000];   % radii [m]            (5-12 km)
E.peak = [  0.25,  0.40,  0.15,  0.30];  % peak swirl [m/s]     (0.1-0.5 m/s)
E.spin = [  -1,     1,     1,     1];    % +1 counter-clockwise, -1 clockwise
end
