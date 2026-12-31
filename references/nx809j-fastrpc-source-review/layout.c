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
