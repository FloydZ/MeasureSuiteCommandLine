#include <stdint.h>

// the constant table lives in .rodata and is reached via a relocation
static const uint64_t table[10] = {3, 1, 4, 1, 5, 9, 2, 6, 5, 3};

void add_two_numbers(uint64_t *o, const uint64_t *i0, const uint64_t *i1) {
    for (int i = 0; i < 10; i++) {
        o[i] = i0[i] * table[i] + i1[i];
    }
}
