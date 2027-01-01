#include "zte_tpd_cfi.h"

typedef void (*tpd_gpio_output_fn)(unsigned char value);

__nocfi void tpd_reset_gpio_output(unsigned char value)
{
  tpd_gpio_output_fn callback; // x8

  callback = *(tpd_gpio_output_fn *)(tpd_cdev + ZTP_OFFSET(slot_reset_gpio));
  if ( callback )
  {
    if ( *((_DWORD *)callback - 1) != (unsigned int)-1560483463 )
      zte_tpd_cfi_fail_x8(callback, (u32)-1560483463);
    callback(value & 1);
  }
}
