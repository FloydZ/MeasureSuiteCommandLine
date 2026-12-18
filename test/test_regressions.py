"""regression tests for bugs fixed in the MS wrapper"""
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
