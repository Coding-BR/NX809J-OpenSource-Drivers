ssize_t get_screen_off_awake(struct file *file, char __user *buffer, size_t count, loff_t *offset)
{
  __int64 a2 = (__int64)buffer;
  __int64 a3 = (__int64)count;
  __int64 *a4 = (__int64 *)offset;

  (void)file;
  __int64 result; // x0
  __int64 v5; // x8
  __int64 v8; // x22
  typeof(((struct ztp_device *)0)->cb_get_screen_off_awake) v10;
  int v12; // w0
  char s[32]; // [xsp+8h] [xbp-18h] BYREF
  __int16 v14; // [xsp+10h] [xbp-10h]
  __int64 v15; // [xsp+18h] [xbp-8h]

  result = 0;
  v15 = *(_QWORD *)(_ReadStatusReg(SP_EL0) + 1808);
  v5 = *a4;
  v14 = 0;
  *(_QWORD *)s = 0;
  if ( !v5 )
  {
    v8 = tpd_cdev;
    v10 = *(typeof(v10) *)(tpd_cdev + ZTP_OFFSET(cb_get_screen_off_awake));
    if ( v10 )
    {
      v10((struct ztp_device *)tpd_cdev);
    }
    printk(unk_3A127, "get_screen_off_awake", *(unsigned int *)(v8 + 1156));
    v12 = snprintf(s, 0xAu, "%u\n", *(_DWORD *)(v8 + 1156));
    result = simple_read_from_buffer(a2, a3, a4, s, v12);
  }
  _ReadStatusReg(SP_EL0);
  return result;
}
