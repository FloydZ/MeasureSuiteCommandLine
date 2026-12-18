"""tests for the C command line interface `MeasureSuiteCommandLine/main.c`"""
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DEPS = ROOT / "deps"
C_CODE = """#include <stdint.h>
void add_two_numbers(uint64_t *o, const uint64_t *i0, const uint64_t *i1) {
    *o = *i0 + *i1;
}
"""
ASM_CODE = "mov rax, [rsi]\nadd rax, [rdx]\nmov [rdi], rax\nret\n"


@pytest.fixture(scope="module")
def main_binary(tmp_path_factory):
    """`main` compiled against the libraries built by `build.sh`"""
    out = tmp_path_factory.mktemp("cli") / "main"
    subprocess.run(["cc", "-std=c11", "-DUSE_MAIN", str(ROOT / "MeasureSuiteCommandLine" / "main.c"),
                    "-I", str(DEPS / "MeasureSuite" / "lib" / "src" / "include"),
                    str(DEPS / "MeasureSuite" / "lib" / "libmeasuresuite.a"),
                    "-L", str(DEPS / "AssemblyLine" / ".libs"), "-l:libassemblyline.a", "-ldl",
                    "-o", str(out)], check=True)
    return str(out)


def test_cli_measures_c_against_asm(main_binary):
    p = subprocess.run([main_binary, C_CODE, ASM_CODE, "add_two_numbers", "1", "2", "1"],
                       capture_output=True, text=True, check=False)
    assert p.returncode == 0, p.stderr
    d = json.loads(p.stdout)
    assert d["stats"]["numFunctions"] == 2
    assert [f["type"] for f in d["functions"]] == ["SHARED_OBJECT", "ASM"]
    assert len(d["cycles"][0]) == 31


def test_cli_invalid_c_code(main_binary):
    p = subprocess.run([main_binary, "not c", ASM_CODE, "f", "1", "2", "1"],
                       capture_output=True, text=True, check=False)
    assert p.returncode != 0


def test_cli_usage(main_binary):
    p = subprocess.run([main_binary], capture_output=True, text=True, check=False)
    assert p.returncode == 1
    assert "arguments" in p.stdout
