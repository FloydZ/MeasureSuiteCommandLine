"""shared fixtures: compile the C test sources into fresh objects."""
import subprocess
from pathlib import Path

import pytest

TEST_DIR = Path(__file__).resolve().parent


def _cc(args):
    subprocess.run(["cc", *map(str, args)], check=True)


@pytest.fixture(scope="session")
def objects(tmp_path_factory):
    """test/c/test.c and test/c/test2.c compiled to .o files"""
    out = tmp_path_factory.mktemp("obj")
    objs = []
    for name in ("test", "test2"):
        obj = out / f"{name}.o"
        _cc(["-c", TEST_DIR / "c" / f"{name}.c", "-o", obj])
        objs.append(str(obj))
    return objs


@pytest.fixture(scope="session")
def shared_object(tmp_path_factory):
    """test/c/test.c compiled to a .so file"""
    so = tmp_path_factory.mktemp("so") / "test.so"
    _cc(["-shared", "-fPIC", TEST_DIR / "c" / "test.c", "-o", so])
    return str(so)
