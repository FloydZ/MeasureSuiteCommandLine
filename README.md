Wrapper around [MeasureSuite](https://github.com/0xADE1A1DE/MeasureSuite).
In fact there are two wrappers. First a simple C command line interface, which
allows you to pass `C` code and the corresponding `asm` block. The program then
compiles automatically the needed shared library for `MeasureSuite` and runs
it. This simple command line interface is then again wrapped in a python library
which allows for an even easier usage.

Build:
----
Run:
```bash
git clone --recursive https://github.com/FloydZ/MeasureSuiteCommandLine
cd MeasureSuiteCommandLine
./build.sh          # builds AssemblyLine and MeasureSuite (`src/MeasureSuiteCommandLine/deps/MeasureSuite/ms`)
pip install -e ".[dev]"
pytest
```
and that should do it. The python package looks for the `ms` binary in
`src/MeasureSuiteCommandLine/deps/MeasureSuite/ms`; set `MS_BINARY=/path/to/ms` to use a different one.

When installed without a checkout (e.g. `pip install MeasureSuiteCommandLine`)
the package does not contain the `ms` binary: build
[MeasureSuite](https://github.com/0xADE1A1DE/MeasureSuite) and either put `ms`
on your `PATH` or set `MS_BINARY`.

If you have `nix` installed you can alternatively run:
```bash
git clone --recursive https://github.com/FloydZ/MeasureSuiteCommandLine
cd MeasureSuiteCommandLine
nix-shell
```
which builds everything (`./build.sh`) and installs the package into `.venv`.

C Interface
----
After `./build.sh`, build it with `cmake -S . -B build && cmake --build build`
(tests: `ctest --test-dir build`). Then a binary `main` is available in
`build`. Use it like so:

```bash
./main "#include <stdint.h>
void add_two_numbers(uint64_t *o, const uint64_t *i0, const uint64_t *i1) { 
        *o = *i0 + *i1;
}" "mov rax, [rsi] 
add rax, [rdx] 
mov [rdi], rax
ret
" add_two_numbers 1 2 1
```
The arguments are: `c_code` `asm_code` `symbol` `arg_width` `arg_num_in`
`arg_num_out`. The C code is compiled into a shared object and measured
against the assembly. The output is the JSON of `MeasureSuite`:
```json
{"stats":{"numFunctions":2,"runtime":0,"incorrect":0,"timer":"PMC"},
 "functions":[{"type":"SHARED_OBJECT"},{"type":"ASM", "chunks":0}],
 "cycles":[[1012,998,...],[1003,1001,...]]}
```

Python Wrapper:
---

Each entry is a path to a `.c`, `.s`, `.asm` (intel syntax), `.o`, `.so` or
`.bin` file, or a string of raw intel assembly.

```python
from MeasureSuiteCommandLine import MS

asm_code = "mov rax, [rsi]\nadd rax, [rdx]\nmov [rdi], rax\nret\n"
ok, d = MS(["src/MeasureSuiteCommandLine/test/c/test.c", asm_code]).num_batches(10).run()
assert ok
print(d.stats.timer, d.medians)
```