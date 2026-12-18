#!/usr/bin/env python3
"""
contains helper functions for the `MS` wrapper
"""
from pathlib import Path
from typing import List, Union, Tuple, Any
import contextlib
import os
import logging
import subprocess
import tempfile


OPT_FLAGS = ["-O3", "-march=native"]
CC = "cc"


def _compile(infile: Union[str, Path]) -> Tuple[bool, str]:
    """
    simple wrapper around `cc` to compile/assemble a given c/s file into a
    shared object. `ms` does not apply relocations when loading a .o file,
    so code using e.g. constants from .rodata would crash.
    """
    fd, outfile = tempfile.mkstemp(suffix=".so")
    os.close(fd)
    cmd = [CC, "-o", outfile, "-shared", "-fPIC", str(infile)] + OPT_FLAGS
    logging.debug(cmd)
    p = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if p.returncode != 0:
        logging.error("MS: could not compile: %s %s", " ".join(cmd), p.stderr)
        return False, outfile

    return True, outfile


def _global_function(file: str) -> str:
    """
    :return the name of the only global function defined in `file`, else ""
    """
    p = subprocess.run(["nm", "--defined-only", "-g", file],
                       capture_output=True, text=True, check=False)
    names = [line.split()[2] for line in p.stdout.splitlines()
             if len(line.split()) == 3 and line.split()[1] == "T"]
    return names[0] if len(names) == 1 else ""


def _remove_files(files: List[str]):
    """ deletes all `files`, ignores already deleted ones """
    for file in files:
        with contextlib.suppress(OSError):
            os.remove(file)


def _write_tmp_file(data: str, suffix=".asm") -> Tuple[bool, str]:
    """
    :param data:
    :param suffix:
    :return
    """
    fd, outfile = tempfile.mkstemp(suffix=suffix)
    with os.fdopen(fd, "w") as f:
        f.write(data)
    return True, outfile


def _check_if_files_exists(files: List[Any], types: Union[None, List[str]]=None):
    """
    check if every file in `files` exists and (if given) it's of any
    type given in `types`.
    :param: files list of files to check
    :param: types
    """
    for i, file in enumerate(files):
        if isinstance(file, Path):
            files[i] = file.absolute()

    for i, file in enumerate(files):
        if not os.path.exists(file):
            logging.error("file not found: %s", file)
            return False, files

        _, file_extension = os.path.splitext(file)
        if types is not None and file_extension not in types:
            logging.error("Dont know this file type: %s", file_extension)
            return False, files
    return True, files
