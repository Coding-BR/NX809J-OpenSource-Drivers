// SPDX-License-Identifier: GPL-2.0-only
extern int syna_tcm_set_up_flash_access(struct tcm_dev *, struct tcm_flash_access *,
				       unsigned int, unsigned int);

int syna_tcm_read_mtp_data(struct tcm_dev *tcm, char *data,
                           unsigned int length, unsigned int offset,
                           unsigned int delay_mode)
{
  struct tcm_flash_access access = {};
  struct tcm_buffer buffer = {};
  __int64 a1 = (__int64)(unsigned long)tcm;
  char *a2 = data;
  unsigned int a3 = length;
  unsigned int a4 = offset;
  unsigned int a5 = delay_mode;
  unsigned int v6; // w20
  unsigned int v10; // w25
  unsigned int v11; // w21
  unsigned int v12; // w0
  __int64 v13; // x2
  __int64 v14; // x2
  unsigned int v15; // w9
  unsigned int flash_mtp_config; // w0
  unsigned int v17; // w20
  void *v18; // x19
  __int64 v19; // x0
  __int64 v20; // x2
  __int64 v21; // x19
  __int64 v22; // x0
  __int64 v23; // x2
  int result; // w0
  void *v25; // x0
  void *v26; // x0
  __int64 v39; // [xsp+90h] [xbp-60h]
  __int64 v40; // [xsp+98h] [xbp-58h]
  __int64 v41; // [xsp+A0h] [xbp-50h] BYREF
  __int64 v42; // [xsp+A8h] [xbp-48h]
  __int64 v43; // [xsp+B0h] [xbp-40h]
  __int64 v44; // [xsp+B8h] [xbp-38h]
  __int64 v45; // [xsp+C0h] [xbp-30h]
  __int64 v46; // [xsp+C8h] [xbp-28h]
  __int64 v47; // [xsp+D0h] [xbp-20h]
  __int64 v48; // [xsp+D8h] [xbp-18h]
  __int64 v49; // [xsp+E0h] [xbp-10h]
  __int64 v50; // [xsp+E8h] [xbp-8h]

  v50 = *(_QWORD *)(_ReadStatusReg(SP_EL0) + 1808);
  v48 = 0;
  v49 = 0;
  v46 = 0;
  v47 = 0;
  v44 = 0;
  v45 = 0;
  v42 = 0;
  v43 = 0;
  v40 = 0;
  v41 = 0;
  v39 = 0;
  if ( !a1 )
  {
    v25 = unk_3365A;
LABEL_32:
    printk(v25, "syna_tcm_read_mtp_data", a3);
    result = -241;
    goto LABEL_29;
  }
  if ( !a2 || (v6 = a3) == 0 )
  {
    v25 = unk_372B2;
    goto LABEL_32;
  }
  v48 = 0;
  v49 = 0;
  v46 = 0;
  v47 = 0;
  v44 = 0;
  v45 = 0;
  v42 = 0;
  v43 = 0;
  v40 = 0;
  v41 = 0;
  v39 = 0;
  if ( a5 )
  {
    v10 = *(_DWORD *)(a1 + 524);
    v11 = *(_DWORD *)(a1 + 488);
  }
  else
  {
    v11 = 0;
    v10 = 0;
  }
  v39 = 0;
  v40 = 0;
  _mutex_init(&v41, "(struct mutex *)ptr", &syna_pal_mutex_alloc___key_8);
  mutex_init((struct mutex *)buffer.mutex);
  v12 = syna_tcm_set_up_flash_access(tcm, &access, v10, v11);
  if ( (v12 & 0x80000000) != 0 )
  {
    v17 = v12;
    v26 = unk_32BC8;
LABEL_38:
    printk(v26, "syna_tcm_read_mtp_data", v13);
    goto LABEL_16;
  }
  if (!access.boot_info) {
    v17 = -EINVAL;
    goto LABEL_16;
  }
  v14 = access.boot_info->version;
  if ( (unsigned int)v14 <= 2 )
  {
    v17 = v12;
    printk(unk_34475, "syna_tcm_read_mtp_data", v14);
    goto LABEL_16;
  }
  if ( access.write_block_size )
    v15 = (v6 + access.write_block_size - 1) / access.write_block_size;
  else
    v15 = 0;
  flash_mtp_config = syna_tcm_read_flash_mtp_config(a1, (__int64)&access, (__int64)&buffer, v15 * access.write_block_size, a4, a5);
  if ( (flash_mtp_config & 0x80000000) != 0 )
  {
    v17 = flash_mtp_config;
    v26 = unk_38FA8;
    goto LABEL_38;
  }
  if ( !buffer.data )
  {
LABEL_40:
    printk(unk_3D41E, "syna_tcm_read_mtp_data", v13);
    v17 = -22;
    goto LABEL_16;
  }
  if ( buffer.buf_size < v6 )
  {
    printk(unk_3944E, "syna_pal_mem_cpy", buffer.buf_size);
    goto LABEL_40;
  }
  memcpy(a2, buffer.data, v6);
  v17 = 0;
LABEL_16:
  if ( *(_BYTE *)(a1 + 9) == 11 )
    syna_tcm_switch_fw_mode(a1, 1, v11);
  if ( buffer.lock_depth )
    printk(unk_34845, "syna_tcm_buf_release", buffer.lock_depth);
  v18 = buffer.data;
  v19 = syna_request_managed_device();
  if ( v19 )
  {
    if ( v18 )
      devm_kfree(v19, v18);
  }
  else
  {
    printk(unk_3BE43, "syna_pal_mem_free", v20);
  }
  if ( (_BYTE)v47 )
    printk(unk_34845, "syna_tcm_buf_release", (unsigned __int8)v47);
  v21 = v39;
  v22 = syna_request_managed_device();
  if ( v22 )
  {
    if ( v21 )
      devm_kfree(v22, v21);
  }
  else
  {
    printk(unk_3BE43, "syna_pal_mem_free", v23);
  }
  result = v17;
LABEL_29:
  _ReadStatusReg(SP_EL0);
  return result;
}
