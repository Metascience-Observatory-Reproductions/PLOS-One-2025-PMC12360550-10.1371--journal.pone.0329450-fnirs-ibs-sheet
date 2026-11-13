% Regenerate 47 cells of the IBS sheet of PMC12360550 (PLOS One 2025, e0329450).
% Runs in MATLAB and in GNU Octave.
%
% MATLAB's default generator (a fresh session, or rng('default')) is the Mersenne Twister seeded
% with 5489. Octave has no rng('default'), so the same Mersenne Twister state is loaded from
% mt19937_seed5489_state.txt (624 state words plus the position word, as Octave expects); the first
% two draws are then 0.8147 and 0.9058, MATLAB's well-known first values.
%
% Three rows of 15 channels (CH2-CH16) of the 1500 ms block follow draw 75 of this stream:
%   draws 75-89   control group, dyad 21 (row 74, columns Y:AM), 8 decimals kept
%   draws 90-104  control group, dyad 22 (row 75, columns Y:AM), 8 decimals kept
%   draws 105-119 experimental group, dyad 12 (row 65, columns D:R), 15 decimals kept
% value = round(-0.05 + 0.1*rand, dp) / 1.00234. C65 (CH1) and S65 (CH17) are CH2 and CH4 of
% row 65 rounded to 9 decimals.

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
first = rand(1, 2);                    % check: 0.8147 0.9058 (counted among the 75 earlier draws)
rand(73, 1);                           % the rest of the 75 earlier draws, discarded
rnd = @(x, dp) round(x * 10^dp) / 10^dp;
g74 = rnd(-0.05 + 0.1*rand(1, 15), 8) / 1.00234;     % Y74:AM74
g75 = rnd(-0.05 + 0.1*rand(1, 15), 8) / 1.00234;     % Y75:AM75
g65 = rnd(-0.05 + 0.1*rand(1, 15), 15) / 1.00234;    % D65:R65
c65 = rnd(g65(1), 9);                                % C65
s65 = rnd(g65(3), 9);                                % S65

T = dlmread('PMC12360550-fnirs-ibs-sheet.csv', ',');   % text cells read as 0
pub = [T(74, 25:39), T(75, 25:39), T(65, 4:18), T(65, 3), T(65, 19)];
gen = [g74, g75, g65, c65, s65];
printf('first draws: %.4f %.4f\n', first);
tol = 0.5 * 10.^(floor(log10(abs(pub))) - 14) + eps(abs(gen));
ok = abs(pub - gen) <= tol;
printf('\n%d of %d cells reproduced at the printed precision in MATLAB/Octave.\n', nnz(ok), numel(ok));
