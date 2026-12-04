BigCrush for the MLCG (m = 2^31 - 1, a = 62,089,911) on Windows + WSL
=====================================================================

1. INSTALL WSL (once)
   - Open PowerShell as Administrator and run:   wsl --install
   - Restart Windows when asked. Ubuntu opens; choose a Linux user name and password.
   - Later, open it from the Start menu: "Ubuntu".

2. COPY THIS FOLDER INTO LINUX
   In the Ubuntu window (adjust the Windows path to where you unzipped it):
       cp -r /mnt/c/Users/<YourName>/Downloads/mlcg31/testu01 ~/
       cd ~/testu01/bigcrush
   (Keep it inside ~ , not under /mnt/c : it is much faster.)

3. BUILD TESTU01 AND THE TEST PROGRAMS (~5 min)
       ./setup_testu01.sh        (asks for your Linux password once)
       ./build.sh

4. SANITY CHECK (~10 s)
       ./check_smallcrush.sh
   Expected: exactly two failures, BirthdaySpacings (eps) and Collision (1 - eps1).
   This is the same result as in the report, so the setup is correct.

5. PREPARE THE LAPTOP
   - Plug it in. Windows Settings > System > Power: set "Sleep" to Never (when plugged in).
   - Pause Windows Update for a day (Settings > Windows Update > Pause), so it doesn't restart.
   - Keep the Ubuntu window open while the tests run (closing it can stop WSL).
   - Best started in the evening and left to run overnight.

6. RUN BIGCRUSH
       sudo apt-get install -y tmux      (once)
       tmux new -s bc
       ./run_bigcrush.sh                 (default: physical cores - 1 jobs in parallel)
   Runs start in order of importance: serial generator, leaped P = 16, references 16807 and 48271,
   then leaped P = 4, 64, 256.
   Each run takes about 3-5 hours. With 4 parallel jobs, all 7 runs take roughly 8-10 hours.
   You may detach with Ctrl-b then d; reattach later with:  tmux attach -t bc
   To check progress at any time:     cat bc_out/progress.log
   If anything is interrupted, just run ./run_bigcrush.sh again: finished runs are skipped,
   unfinished ones restart from the beginning.

7. SEND THE RESULTS
   When progress.log says "All done", copy the results to Windows:
       cp -r bc_out /mnt/c/Users/<YourName>/Desktop/
   and send the 7 files bc_out/bc_*.txt back for analysis.

Files: setup_testu01.sh, build.sh, check_smallcrush.sh, run_bigcrush.sh,
       bigcrush.c, ../smallcrush/smallcrush_mlcg.c (generator = Listing 1 of the manuscript;
       leaped streams via Eqs. 9-10).
