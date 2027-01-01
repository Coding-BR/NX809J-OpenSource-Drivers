#include "zte_tpd_cfi.h"

__nocfi void tpd_resume_work(struct work_struct *work)
{
  (void)work;
  __int64 v0; // x19
  void (__fastcall *v1)(_QWORD); // x8
  __int64 v2; // x0

  v0 = tpd_cdev;
  v1 = *(void (__fastcall **)(_QWORD))(tpd_cdev + ZTP_OFFSET(resume_cb));
  if ( v1 )
  {
    v2 = *(_QWORD *)(tpd_cdev + ZTP_OFFSET(pm_context));
    if ( *((_DWORD *)v1 - 1) != -1066802076 )
      zte_tpd_cfi_fail_x8(v1, (u32)-1066802076);
    v1(v2);
    *(_DWORD *)(v0 + 1192) = 0;
  }
}
