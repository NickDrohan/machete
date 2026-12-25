#!/bin/bash
set -eu
cd "$(dirname "$0")"
echo '8fe32a50b9a4ceab155ed357230679067d9331867dc433b126631f3360b20a26  chess.hpp' | sha256sum -c -
echo '5c0227683c10c18758488d01567d1b480ef81e7e08797206d4e8dcc40fca15ff  opening.bin' | sha256sum -c -
c++ -O3 -std=c++17 -march=native -DNDEBUG -fPIC -shared direct.cpp -o replay.so.part
mv replay.so.part replay.so
sha256sum replay.so direct.cpp
