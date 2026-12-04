function [u, v, psi] = eddy_field(x, y, E, drift)
% EDDY_FIELD  Divergence-free current from a stream function psi (x, y: same-size arrays).
%   psi = sum_i s_i A_i exp(-r_i^2 / (2 R_i^2)) + drift(1)*y - drift(2)*x,
%   A_i = peak_i R_i sqrt(e)  (so the swirl speed of eddy i peaks at r = R_i, value peak_i),
%   u =  d psi/dy,   v = -d psi/dx.
%   Source: py src/glider_rl/fields.py GaussianEddies (lines 54-87) and UniformDrift (lines 38-51).
%   Because u and v are the two cross-derivatives of one scalar psi,
%   du/dx + dv/dy = d2psi/dxdy - d2psi/dydx = 0 exactly.
u = zeros(size(x));  v = zeros(size(x));  psi = zeros(size(x));
for i = 1:numel(E.xc)
    dx = x - E.xc(i);
    dy = y - E.yc(i);
    A  = E.spin(i) * E.peak(i) * E.R(i) * sqrt(exp(1));
    g  = A * exp(-(dx.^2 + dy.^2) / (2 * E.R(i)^2));
    psi = psi + g;
    u   = u - g .* dy / E.R(i)^2;      % d psi / dy
    v   = v + g .* dx / E.R(i)^2;      % -d psi / dx
end
u   = u + drift(1);   v = v + drift(2);
psi = psi + drift(1) * y - drift(2) * x;
end
