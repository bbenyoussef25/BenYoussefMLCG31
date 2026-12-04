# period — random draws per site R and period sufficiency

R = (random numbers drawn until confluence) / (number of sites), for cubic arrays N^3 with
N = 100, 128, 160, 200, 256, 320, 400, 415 and seeding densities 10 %, 1 %, 0.1 %, 0.01 % (32 runs),
single MLCG stream (seed 123), the serial algorithm with the parameters of `base.data`.

```
./build_rscan.sh        # builds bin/product_N from ../ca/serial
./run_rscan.sh          # 32 runs; the largest arrays take several hours each
python3 make_fig13.py    # Figure 13 (fig13.pdf/.png) from rscan.json
```

`rscan_table.txt` and `rscan.json` hold the results used in Tables 8–9 and Figure 13 (R from 27.45 to
29.41). `explore/` holds the two exploratory 128^3 runs quoted in Section 4.4 (persistence and stationary
times 0.2 h and 1 h; R ≈ 125 and 46); run them with `explore/run.sh` after building `bin/product_128`.
