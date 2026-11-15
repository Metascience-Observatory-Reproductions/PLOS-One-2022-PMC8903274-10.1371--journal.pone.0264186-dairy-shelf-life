% Regenerate G(i) of S1 Data, sheet "i": floor(31 + 5*rand) for the 423 items from MATLAB's
% default stream. Runs in MATLAB and GNU Octave (Octave loads the equivalent Mersenne Twister state).
fid = fopen('S1_sheet_i.csv'); hdr = strsplit(fgetl(fid), ','); col = find(strcmp(hdr, 'G(i)'));
T = zeros(0, 1);
while true
  l = fgetl(fid); if ~ischar(l), break; end
  f = strsplit(l, ','); T(end+1, 1) = str2double(f{col});
end
fclose(fid);
if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
u = rand(423, 1);
g = floor(31 + 5 * u);
ok = nnz(g == T);
fprintf('G(i): %d of %d cells reproduced\n', ok, numel(T));
fprintf('\n%d of %d cells reproduced in MATLAB/Octave.\n', ok, numel(T));
if ok ~= numel(T), exit(1); end
