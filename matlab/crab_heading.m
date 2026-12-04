function [h, s] = crab_heading(c, d, V)
% CRAB_HEADING  Zermelo "crab" heading: steer so the GROUND velocity points along d.
%   c = local current [cx cy] (m/s), d = unit vector towards the goal, V = through-water speed.
%   Solve V*[cos h, sin h] + c = s*d  with s >= 0:
%       s = c.d + sqrt(V^2 - (c x d)^2),   V*[cos h, sin h] = s*d - c.
%   If the cross-current exceeds V (or s is tiny) no such heading exists; then point against
%   the cross-current component (same fall-back as Python).
%   Source: py src/glider_rl/planner.py crab_heading (lines 42-57).
along = c(1)*d(1) + c(2)*d(2);
cross = c(1)*d(2) - c(2)*d(1);
disc  = V^2 - cross^2;
s = 0;
if disc >= 0
    s = along + sqrt(disc);
    if s <= 1e-3, s = 0; end
end
if s > 0
    w = s*d - c;
else
    w = -(c - along*d);
end
h = atan2(w(2), w(1));
end
