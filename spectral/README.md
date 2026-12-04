# spectral — lattice quality of a and of the leap multipliers a^P mod m

`spec.py` computes the spectral test exactly: for a multiplier A and dimension k it builds the dual
lattice of the points (x, Ax, …, A^(k−1)x)/m, reduces its basis with LLL in exact rational arithmetic and
finds the shortest vector ν_k by Fincke–Pohst enumeration. The normalized figure of merit is
S_k = ν_k / (γ_k^(1/2) m^(1/k)) with the Hermite constant γ_k; the 25 % criterion is S_k ≥ 0.8.

`scan.py` runs it for P = 1–256 (A = a^P mod m, k = 2–6) and writes `scan.json` (rows `[P, A, [S_2..S_6]]`);
it takes about 30 s and reproduces the stored `scan.json` exactly. `spec.json` holds the values for a,
the tested leap multipliers (P = 4, 16, 64, 256) and the Park–Miller multipliers 16,807 and 48,271.

Results used in the article: Table 3 (hyperplane distances d_k = 1/ν_k for a), Table 5 and Figure 12.
Checks: S_2 = 0.338 for a = 16,807 (published 0.3375); a: S_2..S_6 = 0.893, 0.890, 0.858, 0.863, 0.825.
An independent re-implementation (17 November 2026) reproduced every value in Table 5 and Figure 12.
