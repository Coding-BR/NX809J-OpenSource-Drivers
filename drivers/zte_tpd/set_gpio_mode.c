#include "zte_tpd_cfi.h"

typedef int (*set_gpio_mode_callback_t)(struct ztp_device *context, u8 mode);

__nocfi int set_gpio_mode(u8 mode)
{
  set_gpio_mode_callback_t callback;

  callback = *(set_gpio_mode_callback_t *)(tpd_cdev + 0xf58);
  if (!callback)
    return -EIO;
  if (*((u32 *)callback - 1) != (u32)-506053183)
    zte_tpd_cfi_fail_x9(callback, (u32)-506053183);
  return callback((struct ztp_device *)tpd_cdev, mode);
}
