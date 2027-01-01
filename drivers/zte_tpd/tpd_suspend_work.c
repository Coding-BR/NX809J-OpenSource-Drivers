#include "zte_tpd_cfi.h"

__nocfi void tpd_suspend_work(struct work_struct *work)
{
  (void)work;
  void (__fastcall *v0)(_QWORD); // x8
  __int64 v1; // x0

  v0 = *(void (__fastcall **)(_QWORD))(tpd_cdev + ZTP_OFFSET(suspend_cb));
  if ( v0 )
  {
    v1 = *(_QWORD *)(tpd_cdev + ZTP_OFFSET(pm_context));
    if ( *((_DWORD *)v0 - 1) != -1066802076 )
      zte_tpd_cfi_fail_x8(v0, (u32)-1066802076);
    v0(v1);
  }
}
