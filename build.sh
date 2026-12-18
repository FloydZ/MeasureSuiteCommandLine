#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

# build assemblyline
cd deps/AssemblyLine
./autogen.sh
./configure
make 
cd ../../

# build MeasureSuite
cd deps/MeasureSuite
# apply the patch only once
git apply --reverse --check ../measuresuite.patch 2>/dev/null || git apply ../measuresuite.patch
make
cd ../../
