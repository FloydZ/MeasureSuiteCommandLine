#!/usr/bin/env python3
"""
tests for the MS wrapper
"""

from pathlib import Path

from MeasureSuiteCommandLine import MS

TEST_DIR = Path(__file__).resolve().parent


def test_simple(objects):
    """
    test only object file
    """
    w = MS(files=objects)
    assert not w.error()
    b, d = w.run()
    assert b

    assert d.stats.numFunctions == 2
    assert d.stats.incorrect == 0
    assert d.stats.timer in ("PMC", "RDTSCP")
    assert len(d.functions) == 2
    assert len(d.avgs) == 2
    assert len(d.medians) == 2
    assert len(d.cycles) == 2
    assert len(d.cycles[0]) == 31
    assert len(d.cycles[1]) == 31


def test_compile():
    """
    test the compiler
    """
    files = [str(TEST_DIR / "c" / f) for f in ("test.c", "test2.c")]
    w = MS(files)
    assert not w.error()
    b, d = w.run()
    assert b

    assert d.stats.numFunctions == 2
    assert d.stats.incorrect == 0
    assert d.stats.timer in ("PMC", "RDTSCP")
    assert len(d.functions) == 2
    assert len(d.avgs) == 2
    assert len(d.medians) == 2
    assert len(d.cycles) == 2
    assert len(d.cycles[0]) == 31
    assert len(d.cycles[1]) == 31


def test_assembly():
    """
    test the assembler 
    """
    files = [str(TEST_DIR / "asm" / f) for f in ("test.asm", "test2.asm")]
    w = MS(files)
    assert not w.error()
    b, d = w.run()
    assert b

    assert d.stats.numFunctions == 2
    assert d.stats.incorrect == 0
    assert d.stats.timer in ("PMC", "RDTSCP")
    assert len(d.functions) == 2
    assert len(d.avgs) == 2
    assert len(d.medians) == 2
    assert len(d.cycles) == 2
    assert len(d.cycles[0]) == 31
    assert len(d.cycles[1]) == 31


def test_assembly_str():
    """
    test the
    """
    data = """mov rax, [rsi]
add rax, [rdx]
mov [rdi], rax
ret"""

    files = [data]
    w = MS(files)
    assert not w.error()
    b, d = w.run()
    assert b

    assert d.stats.numFunctions == 1
    assert d.stats.incorrect == 0
    assert d.stats.timer in ("PMC", "RDTSCP")
    assert len(d.functions) == 1
    assert len(d.avgs) == 1
    assert len(d.medians) == 1
    assert len(d.cycles) == 1
    assert len(d.cycles[0]) == 31

