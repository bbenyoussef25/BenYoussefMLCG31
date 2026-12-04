# Directional statistics and Kolmogorov-Smirnov analysis (Sections 4.5-4.6, Tables 10-11, Figures 14 and A3)

analyze_growth.py        serial-emulation studies (arms serial, serialb, leap, block, mrg)
analyze_growth_mpi.py    MPI study (single process P = 1 and leap, block, mrg on 16 ranks)

Both read a run tree <ROOT>/runs/<arm>/rep<k>/{run_summary.dat, growth.dat} and write <ROOT>/results/:
  per_run.csv     T_conf, t50, t90, R, draws per processor, division and migration counts per direction
  arm_summary.csv, summary_all.dat, table_growth.tex, figure (fig14_growth / figA3_growth_mpi)
  tests.txt       growth times: Welch t, two-sample Kolmogorov-Smirnov, TOST equivalence (+-1 %);
                  directional statistics: chi-square isotropy of the pooled division and migration counts,
                  share of runs with p < 0.05 and KS test of the per-run p-values against U(0,1);
                  Kruskal-Wallis tests of the per-run direction fractions (emulation: arms with balanced
                  seeding; MPI: the parallel arms), Bonferroni over the six directions; MPI only: two-sided
                  Mann-Whitney tests of the single process against each parallel arm and direction,
                  Bonferroni and Holm over the 18 tests per kind.

Usage, from a CA folder after the runs:
    cd ../ca/serial && python3 ../../stats/analyze_growth.py .
    cd ../ca/mpi && python3 ../../stats/analyze_growth_mpi.py .

results/ holds the outputs used in the article:
    emul210/    emulation, 128^3, 210 seed cells, 5 arms x 20 replicates
    emul2097/   emulation, 128^3, 2097 seed cells, 5 arms x 20 replicates
    mpi210/     MPI, 128^3, 210 seed cells, P = 1 and 3 arms on 16 ranks x 20 replicates
    mpival64/   validation of the MPI slab code at 64^3 (P = 1-16)
Re-running the scripts on the run folders in ../data reproduces these files exactly (emul210 and mpi210):
    python3 stats/analyze_growth.py data/emul210        # from the repository root; writes data/emul210/results/
    python3 stats/analyze_growth_mpi.py data/mpi210
