int syna_dev_disconnect(struct syna_tcm *tcm)
{
  __int64 a1 = (__int64)tcm;
  void *v3; // x0
  __int64 v4; // x20
  __int64 v5; // x19
  __int64 v7; // x21
  struct device *v8;
  void *v10; // x0

  /* Stop the producer before unregistering the charger observer. */
  if (*(_QWORD *)(a1 + 1072)) {
    cancel_delayed_work_sync(a1 + 968);
    destroy_workqueue(*(_QWORD *)(a1 + 1072));
    *(_QWORD *)(a1 + 1072) = 0;
  }
  syna_charger_stop(tcm);
  if ( *(_BYTE *)(a1 + 1410) )
  {
    v4 = *(_QWORD *)(a1 + 624);
    v5 = a1;
    if ( *(_DWORD *)(a1 + 1404) == 3 )
    {
      printk(unk_398C3, "syna_dev_disconnect");
      struct syna_hw_interface *hw_if = (struct syna_hw_interface *)v4;

      if ( hw_if->power_on )
        hw_if->power_on(hw_if, false);
      goto LABEL_24;
    }
    if ( *(_DWORD *)(v4 + 184) )
    {
      v7 = *(_QWORD *)(v5 + 624);
      v8 = syna_request_managed_device();
      if ( v8 )
      {
        if ( *(int *)(v7 + 184) < 1 )
          goto LABEL_18;
        struct tcm_hw_platform *platform =
            &((struct syna_hw_interface *)v7)->tcm_platform;

        if ( platform->enable_irq )
          platform->enable_irq(platform, false);
        devm_free_irq((struct device *)v8, *(unsigned int *)(v7 + 184), (void *)v5);
        v10 = unk_36071;
        *(_DWORD *)(v7 + 184) = 0;
        *(_BYTE *)(v7 + 188) = 0;
      }
      else
      {
        v10 = unk_3BE43;
      }
      printk("%s", (const char *)v10);
    }
LABEL_18:
    if ( *(_QWORD *)(v5 + 944) )
    {
      input_unregister_device((struct input_dev *)*(_QWORD *)(v5 + 944));
      *(_QWORD *)(v5 + 944) = 0;
    }
    *(_QWORD *)(v5 + 952) = 0;
    *(_DWORD *)(v5 + 960) = 0;
    {
      struct syna_hw_interface *hw_if = (struct syna_hw_interface *)v4;

      if ( hw_if->power_on )
        hw_if->power_on(hw_if, false);
    }
LABEL_24:
    v3 = unk_3604B;
    *(_DWORD *)(v5 + 1404) = 0;
    *(_BYTE *)(v5 + 1410) = 0;
    goto LABEL_25;
  }
  v3 = unk_34798;
LABEL_25:
  printk(v3, "syna_dev_disconnect", "synaptics_tcm");
  return 0;
}
