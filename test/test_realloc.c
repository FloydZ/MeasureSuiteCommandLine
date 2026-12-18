// MeasureSuite: reuse a function slot with more code than it was created with
#include <measuresuite.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
int main(void) {
  measuresuite_t ms = NULL;
  uint8_t small[16], big[4096];
  memset(small, 0xc3, sizeof(small)); // ret
  memset(big, 0x90, sizeof(big));     // nop ...
  big[sizeof(big) - 1] = 0xc3;        // ... ret
  int id = -1;
  if (ms_initialize(&ms, 1, 2, 1)) return 1;
  if (ms_load_data(ms, BIN, small, sizeof(small), NULL, &id)) { puts("load small failed"); return 2; }
  if (ms_load_data(ms, BIN, big, sizeof(big), NULL, &id)) { puts("reload big failed"); return 3; }
  if (ms_measure(ms, 10, 3)) { puts("measure failed"); return 4; }
  puts("ok");
  return ms_terminate(ms);
}
