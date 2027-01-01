ssize_t tp_BBAT_test_read(struct file *file, char __user *buffer, size_t count, loff_t *offset)
{
  __int64 a2 = (__int64)buffer;
  __int64 a3 = (__int64)count;
  __int64 *a4 = (__int64 *)offset;

  (void)file;
  __int64 result; // x0
  __int64 v5; // x8
  typeof(((struct ztp_device *)0)->slot_bbat_read) v9;
  int v10; // w0
  int v13; // w3
  int v14; // w0
  int v15; // w22
  char s[32]; // [xsp+8h] [xbp-18h] BYREF
  __int16 v17; // [xsp+10h] [xbp-10h]
  __int64 v18; // [xsp+18h] [xbp-8h]

  result = 0;
  v18 = *(_QWORD *)(_ReadStatusReg(SP_EL0) + 1808);
  v5 = *a4;
  v17 = 0;
  *(_QWORD *)s = 0;
  if ( !v5 )
  {
    v9 = *(typeof(v9) *)(tpd_cdev + ZTP_OFFSET(slot_bbat_read));
    if ( v9 )
    {
      v10 = v9((struct ztp_device *)tpd_cdev);
      if ( v10 )
      {
        v15 = v10;
        printk("%s", (const char *)unk_3CAA2);
        v13 = v15;
      }
      else
      {
        v13 = 0;
      }
    }
    else
    {
      v13 = 2 * (*(_BYTE *)(tpd_cdev + 20) == 0);
    }
    v14 = snprintf(s, 0xAu, "%d\n", v13);
    result = simple_read_from_buffer(a2, a3, a4, s, v14);
  }
  _ReadStatusReg(SP_EL0);
  return result;
}
