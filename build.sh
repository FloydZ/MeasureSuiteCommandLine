#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# make sure the submodules are there (no-op outside of a git checkout)
git submodule update --init 2>/dev/null || true

# go into the package directory
cd src/MeasureSuiteCommandLine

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

# going back to the main project directory (not package directory)
cd ../..
