#include "zte_tpd_cfi.h"

#include "defs.h"

__nocfi int suspend_tp_need_awake(void)
{
  int (*v0)(void); // x8

  v0 = *(int (**)(void))(tpd_cdev + ZTP_OFFSET(slot_need_awake));
  if ( !v0 )
    return 0;
  if ( *((_DWORD *)v0 - 1) != -2139014615 )
    zte_tpd_cfi_fail_x8(v0, (u32)-2139014615);
  return v0() & 1;
}
