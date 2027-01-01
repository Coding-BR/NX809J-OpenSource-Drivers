// SPDX-License-Identifier: GPL-2.0-only
#include <linux/devcoredump.h>
#include <linux/completion.h>
#include <linux/device.h>
#include <linux/dma-buf.h>
#include <linux/dma-mapping.h>
#include <linux/dma-resv.h>
#include <linux/idr.h>
#include <linux/list.h>
#include <linux/miscdevice.h>
#include <linux/module.h>
#include <linux/of_address.h>
#include <linux/of.h>
#include <linux/sort.h>
#include <linux/of_platform.h>
#include <linux/iommu.h>
#include <linux/genalloc.h>
#include <linux/scatterlist.h>
#include <linux/slab.h>
#include <linux/delay.h>
#include <linux/pm_qos.h>
#include "include/uapi/misc/fastrpc.h"
#include "include/linux/fastrpc.h"
#include <linux/of_reserved_mem.h>
#include <linux/cred.h>
#include <linux/arch_topology.h>
#include <linux/mem-buf.h>
#include <soc/qcom/secure_buffer.h>
#include "dsp/fastrpc_shared.h"

#define OFFSET(name, type, field) const unsigned long name = __builtin_offsetof(struct type, field)
#define SIZE(name, type) const unsigned long name = sizeof(struct type)
OFFSET(nx_layout_user_cctx, fastrpc_user, cctx);
OFFSET(nx_layout_user_lock, fastrpc_user, dspsignals_lock);
OFFSET(nx_layout_user_groups, fastrpc_user, signal_groups);
OFFSET(nx_layout_channel_dev, fastrpc_channel_ctx, dev);
OFFSET(nx_layout_signal_comp, fastrpc_dspsignal, comp);
OFFSET(nx_layout_signal_state, fastrpc_dspsignal, state);
SIZE(nx_layout_signal_size, fastrpc_dspsignal);
OFFSET(nx_layout_request_id, fastrpc_internal_dspsignal, signal_id);
OFFSET(nx_layout_request_timeout, fastrpc_internal_dspsignal, timeout_usec);
OFFSET(nx_layout_file_private, file, private_data);
OFFSET(nx_layout_user_refcount, fastrpc_user, refcount);
OFFSET(nx_layout_channel_lock, fastrpc_channel_ctx, lock);
OFFSET(nx_layout_channel_teardown, fastrpc_channel_ctx, teardown);
OFFSET(nx_layout_channel_refcount, fastrpc_channel_ctx, refcount);
OFFSET(nx_layout_channel_invoke_count, fastrpc_channel_ctx, invoke_cnt);
OFFSET(nx_layout_channel_wait_queue, fastrpc_channel_ctx, ssr_wait_queue);
OFFSET(nx_layout_channel_valid_attributes, fastrpc_channel_ctx, valid_attributes);
OFFSET(nx_layout_channel_attributes, fastrpc_channel_ctx, dsp_attributes);
#define IOCTL(name) const unsigned long nx_ioctl_##name = FASTRPC_IOCTL_##name
IOCTL(ALLOC_DMA_BUFF);
IOCTL(FREE_DMA_BUFF);
IOCTL(INVOKE);
IOCTL(INIT_ATTACH);
IOCTL(INIT_CREATE);
IOCTL(MMAP);
IOCTL(MUNMAP);
IOCTL(INIT_ATTACH_SNS);
IOCTL(INIT_CREATE_STATIC);
IOCTL(MEM_MAP);
IOCTL(MEM_UNMAP);
IOCTL(MULTIMODE_INVOKE);
IOCTL(GET_DSP_INFO);
OFFSET(nx_layout_cap_domain, fastrpc_ioctl_capability, domain);
OFFSET(nx_layout_cap_attribute, fastrpc_ioctl_capability, attribute_id);
OFFSET(nx_layout_cap_value, fastrpc_ioctl_capability, capability);
SIZE(nx_layout_cap_size, fastrpc_ioctl_capability);
OFFSET(nx_layout_inv_handle, fastrpc_enhanced_invoke, inv.handle);
OFFSET(nx_layout_inv_scalars, fastrpc_enhanced_invoke, inv.sc);
OFFSET(nx_layout_inv_args, fastrpc_enhanced_invoke, inv.args);
OFFSET(nx_layout_arg_ptr, fastrpc_invoke_args, ptr);
OFFSET(nx_layout_arg_length, fastrpc_invoke_args, length);
OFFSET(nx_layout_arg_fd, fastrpc_invoke_args, fd);
SIZE(nx_layout_arg_size, fastrpc_invoke_args);
/* Prefix of struct fastrpc_common in dsp/fastrpc.c. */
#include <linux/hashtable.h>
struct nx_common_prefix {
	spinlock_t glock;
	struct mutex gmut;
	struct mutex hmut;
	DECLARE_HASHTABLE(fastrpc_domains_table, 8);
};
OFFSET(nx_layout_common_hmut, nx_common_prefix, hmut);
OFFSET(nx_layout_common_domains, nx_common_prefix, fastrpc_domains_table);
const unsigned long nx_layout_common_domains_size =
	sizeof(((struct nx_common_prefix *)0)->fastrpc_domains_table);
OFFSET(nx_layout_domain_node, fastrpc_domain, node);
OFFSET(nx_layout_domain_id, fastrpc_domain, id);
OFFSET(nx_layout_user_state, fastrpc_user, state);
OFFSET(nx_layout_user_device, fastrpc_user, device);
OFFSET(nx_layout_user_tgid_frpc, fastrpc_user, tgid_frpc);
OFFSET(nx_layout_user_pd_type, fastrpc_user, pd_type);
OFFSET(nx_layout_device_fl, fastrpc_device, fl);
OFFSET(nx_layout_device_handle, fastrpc_device, handle);
SIZE(nx_layout_device_size, fastrpc_device);
const unsigned long nx_layout_state_default = DEFAULT_PROC_STATE;
const unsigned long nx_layout_state_complete = DSP_CREATE_COMPLETE;
const unsigned long nx_layout_pd_sensors = SENSORS_STATICPD;
const unsigned long nx_layout_pd_user = USERPD;
const unsigned long nx_layout_pd_unsigned = USER_UNSIGNEDPD_POOL;
OFFSET(nx_layout_channel_domain, fastrpc_channel_ctx, domain);
OFFSET(nx_layout_user_secure, fastrpc_user, is_secure_dev);
OFFSET(nx_layout_user_sctx, fastrpc_user, sctx);
OFFSET(nx_layout_user_spd, fastrpc_user, spd);
OFFSET(nx_layout_user_servloc, fastrpc_user, servloc_name);
OFFSET(nx_layout_channel_spd, fastrpc_channel_ctx, spd);
SIZE(nx_layout_spd_size, fastrpc_static_pd);
OFFSET(nx_layout_spd_name, fastrpc_static_pd, servloc_name);
OFFSET(nx_layout_spd_up, fastrpc_static_pd, ispdup);
OFFSET(nx_layout_domain_type, fastrpc_domain, type);
const unsigned long nx_layout_spd_count = FASTRPC_MAX_SPD;
const unsigned long nx_layout_type_lpass = FASTRPC_LPASS;
const unsigned long nx_layout_type_sdsp = FASTRPC_SDSP;
const unsigned long nx_layout_msg_zero_pid = KERNEL_MSG_WITH_ZERO_PID;
const unsigned long nx_layout_init_handle = FASTRPC_INIT_HANDLE;
const unsigned long nx_layout_init_attach_scalar = FASTRPC_SCALARS(FASTRPC_RMID_INIT_ATTACH, 1, 0);
OFFSET(nx_layout_channel_cpuinfo, fastrpc_channel_ctx, cpuinfo_todsp);
OFFSET(nx_layout_channel_cpuinfo_status, fastrpc_channel_ctx, cpuinfo_status);
const unsigned long nx_layout_cpuinfo_handle = FASTRPC_DSP_UTILITIES_HANDLE;
const unsigned long nx_layout_cpuinfo_scalar = FASTRPC_SCALARS(1, 1, 0);
const unsigned long nx_layout_pd_root = ROOT_PD;
OFFSET(nx_layout_channel_devptr, fastrpc_channel_ctx, dev);
OFFSET(nx_layout_channel_sessions, fastrpc_channel_ctx, session);
OFFSET(nx_layout_channel_sesscount, fastrpc_channel_ctx, sesscount);
OFFSET(nx_layout_channel_pd_type, fastrpc_channel_ctx, pd_type);
OFFSET(nx_layout_user_sharedcb, fastrpc_user, sharedcb);
SIZE(nx_layout_pool_size, fastrpc_pool_ctx);
OFFSET(nx_layout_pool_pd, fastrpc_pool_ctx, pd_type);
OFFSET(nx_layout_pool_secure, fastrpc_pool_ctx, secure);
OFFSET(nx_layout_pool_shared, fastrpc_pool_ctx, sharedcb);
OFFSET(nx_layout_pool_count, fastrpc_pool_ctx, smmucount);
OFFSET(nx_layout_pool_usecount, fastrpc_pool_ctx, usecount);
OFFSET(nx_layout_pool_valid, fastrpc_pool_ctx, smmucb[DEFAULT_SMMU_IDX].valid);
struct nx_common_session_prefix {
    spinlock_t glock;
    struct mutex gmut;
    struct mutex hmut;
    DECLARE_HASHTABLE(fastrpc_domains_table, 8);
    int dsp_counter[FASTRPC_MAX_DSP_TYPE];
    struct idr mdctx_idr;
    bool is_trusted_vm;
    struct dentry *debugfs_root;
};
OFFSET(nx_layout_common_trusted, nx_common_session_prefix, is_trusted_vm);
const unsigned long nx_layout_max_sessions = FASTRPC_MAX_SESSIONS;
const unsigned long nx_layout_pd_default = DEFAULT_UNUSED;
const unsigned long nx_layout_pd_cpz = CPZ_USERPD;
const unsigned long nx_layout_pd_ext = EXT_MAP_PD_TYPE;
OFFSET(nx_layout_common_dsp_counter, nx_common_session_prefix, dsp_counter);
OFFSET(nx_layout_common_idr, nx_common_session_prefix, mdctx_idr);
OFFSET(nx_layout_common_debugfs, nx_common_session_prefix, debugfs_root);
const unsigned long nx_layout_dsp_count = FASTRPC_MAX_DSP_TYPE;

/* Message layout used at the transport boundary. */
#include <linux/sched.h>
OFFSET(nx_layout_task_pid, task_struct, pid);
OFFSET(nx_layout_user_tgid, fastrpc_user, tgid_frpc);
OFFSET(nx_layout_user_pd, fastrpc_user, pd_type);
OFFSET(nx_layout_ctx_fl, fastrpc_invoke_ctx, fl);
OFFSET(nx_layout_ctx_sc, fastrpc_invoke_ctx, sc);
OFFSET(nx_layout_ctx_id, fastrpc_invoke_ctx, ctxid);
OFFSET(nx_layout_ctx_size, fastrpc_invoke_ctx, msg_sz);
OFFSET(nx_layout_ctx_buf, fastrpc_invoke_ctx, buf);
OFFSET(nx_layout_ctx_msg, fastrpc_invoke_ctx, msg);
OFFSET(nx_layout_buf_phys, fastrpc_buf, phys);
SIZE(nx_layout_msg_size, fastrpc_msg);
OFFSET(nx_layout_msg_pid, fastrpc_msg, pid);
OFFSET(nx_layout_msg_tid, fastrpc_msg, tid);
OFFSET(nx_layout_msg_ctx, fastrpc_msg, ctx);
OFFSET(nx_layout_msg_handle, fastrpc_msg, handle);
OFFSET(nx_layout_msg_sc, fastrpc_msg, sc);
OFFSET(nx_layout_msg_addr, fastrpc_msg, addr);
OFFSET(nx_layout_msg_length, fastrpc_msg, size);
const unsigned long nx_layout_root_pd = ROOT_PD;
const unsigned long nx_layout_sensors_pd = SENSORS_STATICPD;
const unsigned long nx_layout_zero_pid = KERNEL_MSG_WITH_ZERO_PID;
const unsigned long nx_layout_prio_pos = PRIORITY_POS_IN_FRPC_TID;
const unsigned long nx_layout_prio_mask = FRPC_TID_PRIO_MASK;
OFFSET(nx_layout_channel_tx_lock, fastrpc_channel_ctx, gmsg_log.tx_lock);
OFFSET(nx_layout_channel_tx_index, fastrpc_channel_ctx, gmsg_log.tx_index);
OFFSET(nx_layout_channel_tx_msgs, fastrpc_channel_ctx, gmsg_log.tx_msgs);
SIZE(nx_layout_tx_size, fastrpc_tx_msg);
OFFSET(nx_layout_tx_msg, fastrpc_tx_msg, msg);
OFFSET(nx_layout_tx_error, fastrpc_tx_msg, rpmsg_send_err);
OFFSET(nx_layout_tx_ns, fastrpc_tx_msg, ns);
const unsigned long nx_layout_tx_count = GLINK_MSG_HISTORY_LEN;
