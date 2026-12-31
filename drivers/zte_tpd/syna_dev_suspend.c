int syna_dev_suspend(struct device *dev)
{
  __int64 a1 = (__int64)dev;
  __int64 v3; // x19
  __int64 v5; // x21
  _BOOL8 v6; // x2
  __int64 v8; // x8
  __int64 v9; // x0
  __int64 v10; // x2
  void *v12; // x0

  v3 = *(_QWORD *)(a1 + 152);
  if ( *(_DWORD *)(v3 + 1404) == 1 )
  {
    v5 = *(_QWORD *)(v3 + 624);
    printk(unk_3BF3F, "syna_dev_suspend");
    v6 = (*(_DWORD *)(v3 + 1456) | *(_DWORD *)(v3 + 1476)) != 0;
    *(_BYTE *)(v3 + 1409) = v6;
    printk(unk_347BF, "syna_dev_suspend", v6);
    if ( !v3 )
    {
LABEL_16:
      printk(unk_3D163, "syna_dev_suspend");
      return -5;
    }
    v8 = *(_QWORD *)(v3 + 624);
    v9 = *(_QWORD *)v3;
    if ( *(_DWORD *)(v8 + 184) && (*(_BYTE *)(v8 + 188) & 1) != 0 )
      v10 = 0;
    else
      v10 = *(unsigned int *)(v9 + 524);
    if ( *(_BYTE *)(v3 + 1409) == 1 )
    {
      if ( (syna_dev_enable_lowpwr_gesture((struct syna_tcm *)v3, 1, v10) & 0x80000000) != 0 )
      {
        v12 = unk_37671;
LABEL_15:
        printk(v12, "syna_dev_enter_lowpwr_sensing");
        goto LABEL_16;
      }
    }
    else
    {
      if ( (*(_BYTE *)(v3 + 1408) & 1) != 0 )
        goto LABEL_18;
      if ( (syna_tcm_sleep(v9, 1, v10) & 0x80000000) != 0 )
      {
        v12 = unk_376A7;
        goto LABEL_15;
      }
    }
    msleep(100);
LABEL_18:
    *(_DWORD *)(v3 + 1404) = 2;
    syna_dev_free_input_events((struct syna_tcm *)v3);
    syna_tcm_clear_command_processing(*(_QWORD *)v3);
    if ( (*(_BYTE *)(v3 + 1409) & 1) == 0 )
    {
      struct tcm_hw_platform *platform =
          &((struct syna_hw_interface *)v5)->tcm_platform;

      if ( platform->enable_irq )
        platform->enable_irq(platform, false);
    }
    *(_DWORD *)(v3 + 1504) = 0;
    printk(unk_360F0, "syna_dev_suspend");
  }
  return 0;
}
