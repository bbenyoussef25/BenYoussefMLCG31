#!/bin/bash
# Installs build tools, then builds and installs TestU01 1.2.3 into $HOME/testu01
set -e
sudo apt-get update
sudo apt-get install -y build-essential autoconf automake libtool git
cd "$HOME"
[ -d TestU01-2009 ] || git clone https://github.com/umontreal-simul/TestU01-2009.git
cd TestU01-2009
chmod +x configure install-sh config.guess config.sub depcomp missing ltmain.sh 2>/dev/null || true
autoreconf -fi
# GCC 15 defaults to C23, which rejects TestU01's old-style (K&R) declarations: build as C17
./configure --prefix="$HOME/testu01" CFLAGS="-O2 -std=gnu17"
make -j"$(nproc)"
make install
echo
echo "TestU01 installed in $HOME/testu01"
