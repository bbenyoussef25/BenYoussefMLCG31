# rngcheck — seed initialization and leaped generation of rng_arms.f90, without MPI

`drv.f90` calls `randmze` and `randmlc` of `../rng_arms.f90` for one rank (no rng.data: leap arm, y1 = 123,
replicate 0) and prints the start state and the first four integer states and uniforms.

    mpif90 -o drv ../prng_streams.f90 ../rng_arms.f90 drv.f90     # the mpi module is used only for the run summary
    (./drv 0 1; for r in 0 1 2 3; do ./drv $r 4; done) | diff - expected.txt

Run it in a folder without an rng.data file. Rank r of P starts at a^r y1 (mod m) and draw j returns
a^(jP + r) y1 / m (m = 2^31 - 1, a = 62,089,911): rank 0 of 4 returns the 4th, 8th, ... serial outputs, rank r
the (4+r)th, (8+r)th, ...; the first P - 1 serial outputs are the start states of ranks 1 .. P-1, and a seed is
never returned. `../../../verify/verify.py` checks expected.txt against these formulas.
