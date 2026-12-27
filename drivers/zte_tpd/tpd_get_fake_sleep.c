int tpd_get_fake_sleep(struct ztp_device *cdev)
{
  unsigned long a1 = (unsigned long)cdev;
  __int64 v1; // x9

  v1 = *(_QWORD *)(a1 + ZTP_OFFSET(syna));
  *(_DWORD *)(a1 + 1152) = *(_DWORD *)(v1 + 1512);
  return 0;
}
