#include "defs.h"

extern int syna_spi_write(struct tcm_hw_platform *, u8 *, unsigned int);

__int64 sub_1DDE0(_DWORD *a1, int a2)
{
  *a1 = 0;
  a1[1] = a2;
  return syna_spi_write((struct tcm_hw_platform *)a1, 0, 0);
}

