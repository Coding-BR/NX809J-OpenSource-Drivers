int tpd_init_tpinfo(struct ztp_device *cdev)
{
  unsigned long a1 = (unsigned long)cdev;
  __int64 v4; // x20
  int v6; // w8

  v4 = *(_QWORD *)(a1 + ZTP_OFFSET(syna));
  printk(unk_34878, "tpd_init_tpinfo");
  *(_DWORD *)(a1 + ZTP_OFFSET(ic_type)) = 1;
  strcpy((char *)(a1 + ZTP_OFFSET(chip_name)), "synaptics_3910V");
  v6 = *(_DWORD *)(*(_QWORD *)v4 + 12LL);
  *(_DWORD *)(a1 + ZTP_OFFSET(spi_number)) = 4;
  *(_DWORD *)(a1 + ZTP_OFFSET(firmware_version)) = v6;
  *(_DWORD *)(a1 + ZTP_OFFSET(config_version)) = __rev16(*(unsigned __int16 *)(*(_QWORD *)v4 + 198LL));
  return 0;
}
