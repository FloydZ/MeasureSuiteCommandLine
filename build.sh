#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

# build assemblyline
cd deps/AssemblyLine
./autogen.sh
# libmeasuresuite.so links the static libassemblyline.a, so it must be PIC
./configure --with-pic
make 
cd ../../

# build MeasureSuite
cd deps/MeasureSuite
# start from the upstream sources, so an updated patch always applies
git checkout -- . 2>/dev/null || true
git apply --reverse --check ../measuresuite.patch 2>/dev/null || git apply ../measuresuite.patch
# the top-level Makefile never rebuilds the library, so build it first
make -C lib libmeasuresuite.a libmeasuresuite.so
make
cd ../../
