"""regression tests for bugs fixed in the MS wrapper"""
import gc
import os
import subprocess
from pathlib import Path

from MeasureSuiteCommandLine import MS

TEST_DIR = Path(__file__).resolve().parent
ASM = str(TEST_DIR / "asm" / "test.asm")
ASM_CODE = "mov rax, [rsi]\nadd rax, [rdx]\nmov [rdi], rax\nret\n"


def test_options_are_passed(objects):
    # --check needs equivalent functions, test.c writes 10 elements
    w = MS([objects[0], objects[0]])
    w.width(10).input(2).output(1).num_batches(7).batch_size(10).check()
    b, d = w.run()
    assert b
    assert len(d.cycles[0]) == 7


def test_negative_option_is_ignored():
    b, d = MS([ASM]).width(-1).run()
    assert b
    assert len(d.cycles[0]) == 31


def test_shared_object_with_symbol(shared_object):
    w = MS([shared_object], symbol_="add_two_numbers")
    assert not w.error()
    b, _ = w.run()
    assert b


def test_shared_object_without_symbol_is_an_error(shared_object):
    assert MS([shared_object]).error()


def test_gas_assembly_file():
    b, d = MS([str(TEST_DIR / "asm" / "test.s")]).run()
    assert b
    assert d.stats.numFunctions == 1


def test_c_with_constant_table():
    # .rodata needs relocations, which `ms` does not apply when loading a .o
    b, d = MS([str(TEST_DIR / "c" / "rodata.c")]).run()
    assert b
    assert d.stats.numFunctions == 1


def test_path_objects():
    b, _ = MS([Path(ASM)]).run()
    assert b


def test_caller_list_is_not_mutated():
    files = [ASM_CODE]
    MS(files)
    assert files == [ASM_CODE]


def test_independent_of_cwd(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    w = MS([ASM])
    assert not w.error()
    assert w.run()[0]


def test_failed_run_returns_false():
    b, d = MS(["this is not assembly"]).run()
    assert not b
    assert d == {}


def test_temp_files_are_removed():
    w = MS([ASM_CODE, str(TEST_DIR / "c" / "test.c")])
    tmp_files = list(w._MS__files)  # generated .asm and .so
    assert all(os.path.exists(f) for f in tmp_files)
    del w
    gc.collect()
    assert not any(os.path.exists(f) for f in tmp_files)


def test_missing_file_is_an_error():
    assert MS(["does_not_exist.c"]).error()
    assert MS(["does/not/exist.o"]).error()


def test_object_with_constant_table(tmp_path):
    # a .o using .rodata is linked into a .so, `ms` cannot relocate a .o
    obj = tmp_path / "rodata.o"
    subprocess.run(["cc", "-O3", "-fPIC", "-c", str(TEST_DIR / "c" / "rodata.c"), "-o", str(obj)], check=True)
    b, d = MS([str(obj)]).run()
    assert b
    assert d.stats.numFunctions == 1


def test_object_with_two_functions_falls_back(tmp_path):
    # no unique function to pass as symbol: `ms` loads the .o and picks the first one
    src = tmp_path / "two.c"
    src.write_text("void f(long *o, long *a, long *b) { *o = *a + *b; }\n"
                   "void g(long *o, long *a, long *b) { *o = *a - *b; }\n")
    obj = tmp_path / "two.o"
    subprocess.run(["cc", "-c", str(src), "-o", str(obj)], check=True)
    w = MS([str(obj)])
    assert not w.error()
    assert w.run()[0]


def test_binary_from_env(monkeypatch):
    from MeasureSuiteCommandLine.ms import _find_binary
    monkeypatch.setenv("MS_BINARY", "/some/where/ms")
    assert _find_binary() == "/some/where/ms"


def test_missing_binary_is_an_error(monkeypatch):
    monkeypatch.setattr(MS, "BINARY_PATH", "/does/not/exist/ms")
    assert MS([ASM]).error()


def test_hybrid_cpu_list(tmp_path, monkeypatch):
    from MeasureSuiteCommandLine import ms
    cpus = tmp_path / "cpus"
    cpus.write_text("0-3,6,8-9\n")
    monkeypatch.setattr(ms, "HYBRID_CPUS", str(cpus))
    assert ms._counting_cpus() == {0, 1, 2, 3, 6, 8, 9}
    monkeypatch.setattr(ms, "HYBRID_CPUS", str(tmp_path / "missing"))
    assert ms._counting_cpus() == set()


def test_run_pinned_to_counting_cpus(tmp_path, monkeypatch):
    from MeasureSuiteCommandLine import ms
    cpus = tmp_path / "cpus"
    cpus.write_text("0\n")
    monkeypatch.setattr(ms, "HYBRID_CPUS", str(cpus))
    assert MS([ASM]).run()[0]


def test_single_instruction_assembly():
    # MeasureSuite sized the code buffer by the text length, AssemblyLine needs 20 bytes
    b, d = MS(["ret"]).run()
    assert b
    assert d.stats.numFunctions == 1
