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
./build.sh          # builds AssemblyLine and MeasureSuite (`deps/MeasureSuite/ms`)
pip install -e ".[dev]"
pytest
```
and that should do it. The python package looks for the `ms` binary in
`deps/MeasureSuite/ms`; set `MS_BINARY=/path/to/ms` to use a different one. If you have `nix` install you can alternatively run:
```bash
git clone --recursive https://github.com/FloydZ/MeasureSuiteCommandLine
cd MeasureSuiteCommandLine
nix-shell
```
NOTE: currently the nix approach is broken, as the relative import from git 
via `requirements` is not possible.

C Interface (experimental, not built by `build.sh`)
----
Build it with `mkdir build && cd build && cmake .. && make`. Then a binary
`main` is available in `build`. Use it like so:

```bash
./main "#include <stdint.h>
void add_two_numbers(uint64_t *o, const uint64_t *i0, const uint64_t *i1) { 
        *o = *i0 + *i1;
}" "mov rax, [rsi] 
add rax, [rdx] 
mov [rdi], rax
ret
"
```

After everything run successful you should see the output:
```json    
{
"stats":
  {
   "countA": 1,
   "countB": 1,
   "chunksA": 0,
   "chunksB": 0,
   "batchSize": 1,
   "numBatches": 1,
   "runtime": 0,
   "runOrder": "ba",
   "checkResult": true
   },
"times": [[-1,4792,1196],[798,-1,771]]
}
```

Python Wrapper:
---

Each entry is a path to a `.c`, `.s`, `.asm` (intel syntax), `.o`, `.so` or
`.bin` file, or a string of raw intel assembly.

```python
from MeasureSuiteCommandLine import MS

asm_code = "mov rax, [rsi]\nadd rax, [rdx]\nmov [rdi], rax\nret\n"
ok, d = MS(["test/c/test.c", asm_code]).num_batches(10).run()
assert ok
print(d.stats.timer, d.medians)
```