// SPDX-License-Identifier: GPL-2.0-only
/*
 * Copyright (c) 2023 Qualcomm Innovation Center, Inc. All rights reserved.
 *
 * MIPI OST framing protocol for STM devices.
 */

#include <linux/configfs.h>
#include <linux/module.h>
#include <linux/device.h>
#include <linux/slab.h>
#include <linux/stm.h>
#include "stm.h"


#define OST_TOKEN_STARTSIMPLE		(0x10)
#define OST_VERSION_MIPI1		(0x10 << 8)

/* entity id to identify the source*/
#define OST_ENTITY_FTRACE		(0x01 << 16)
#define OST_ENTITY_CONSOLE		(0x02 << 16)

#define OST_CONTROL_PROTOCOL		(0x0 << 24)

/*
 * OST Base Protocol Header
 *
 * Position	Bits	Field Name
 *      0       8       STARTSIMPLE
 *      1       8       Version
 *      2       8       Entity ID
 *      3       8       protocol ID
 */
#define DATA_HEADER (OST_TOKEN_STARTSIMPLE | OST_VERSION_MIPI1 | \
			OST_CONTROL_PROTOCOL)

#define STM_MAKE_VERSION(ma, mi)	((ma << 8) | mi)
#define STM_HEADER_MAGIC		(0x5953)

enum ost_entity_type {
	OST_ENTITY_TYPE_NONE,
	OST_ENTITY_TYPE_FTRACE,
	OST_ENTITY_TYPE_CONSOLE,
};

static const char * const str_ost_entity_type[] = {
	[OST_ENTITY_TYPE_NONE]		= "none",
	[OST_ENTITY_TYPE_FTRACE]	= "ftrace",
	[OST_ENTITY_TYPE_CONSOLE]	= "console",
};

struct ost_policy_node {
	enum ost_entity_type	entity_type;
};

struct ost_output {
	struct ost_policy_node	node;
};

/* Set default entity type as none */
static void ost_policy_node_init(void *priv)
{
	struct ost_policy_node *pn = priv;

	pn->entity_type = OST_ENTITY_TYPE_NONE;
}

static int ost_output_open(void *priv, struct stm_output *output)
{
	struct ost_policy_node *pn = priv;
	struct ost_output *opriv;

	opriv = kzalloc(sizeof(*opriv), GFP_ATOMIC);
	if (!opriv)
		return -ENOMEM;

	memcpy(&opriv->node, pn, sizeof(opriv->node));
	output->pdrv_private = opriv;
	return 0;
}

static void ost_output_close(struct stm_output *output)
{
	kfree(output->pdrv_private);
}

static ssize_t ost_t_policy_entity_show(struct config_item *item,
				char *page)
{
	struct ost_policy_node *pn = to_pdrv_policy_node(item);

	return scnprintf(page, PAGE_SIZE, "%s\n",
			str_ost_entity_type[pn->entity_type]);
}

static ssize_t
ost_t_policy_entity_store(struct config_item *item, const char *page,
			size_t count)
{
	struct mutex *mutexp = &item->ci_group->cg_subsys->su_mutex;
	struct ost_policy_node *pn = to_pdrv_policy_node(item);
	char str[10] = "";

	mutex_lock(mutexp);
	if (sscanf(page, "%s", str) != 1)
		return -EINVAL;
	mutex_unlock(mutexp);

	if (!strcmp(str, str_ost_entity_type[OST_ENTITY_TYPE_FTRACE]))
		pn->entity_type = OST_ENTITY_TYPE_FTRACE;
	else if (!strcmp(str, str_ost_entity_type[OST_ENTITY_TYPE_CONSOLE]))
		pn->entity_type = OST_ENTITY_TYPE_CONSOLE;
	else
		return -EINVAL;
	return count;
}
CONFIGFS_ATTR(ost_t_policy_, entity);

static ssize_t ost_t_policy_entity_available_show(struct config_item *item,
				char *page)
{
	return scnprintf(page, PAGE_SIZE, "%s\n", "ftrace console");
}
CONFIGFS_ATTR_RO(ost_t_policy_, entity_available);

static struct configfs_attribute *ost_t_policy_attrs[] = {
	&ost_t_policy_attr_entity,
	&ost_t_policy_attr_entity_available,
	NULL,
};

static ssize_t notrace ost_write(struct stm_data *data,
		struct stm_output *output, unsigned int chan,
		const char *buf, size_t count)
{
	unsigned int c = output->channel + chan;
	unsigned int m = output->master;
	const unsigned char nil = 0;
	u32 header = DATA_HEADER;
	u8 trc_hdr[16];
	ssize_t sz;

	struct ost_output *op = output->pdrv_private;

	/*
	 * Identify the source by entity type.
	 * If entity type is not set, return error value.
	 */
	if (op->node.entity_type == OST_ENTITY_TYPE_FTRACE) {
		header |= OST_ENTITY_FTRACE;
	} else if (op->node.entity_type == OST_ENTITY_TYPE_CONSOLE) {
		header |= OST_ENTITY_CONSOLE;
	} else {
		pr_debug("p_ost: Entity must be set for trace data.");
		return -EINVAL;
	}

	/*
	 * STP framing rules for OST frames:
	 *   * the first packet of the OST frame is marked;
	 *   * the last packet is a FLAG with timestamped tag.
	 */
	/* Message layout: HEADER / DATA / TAIL */
	/* HEADER */
	sz = data->packet(data, m, c, STP_PACKET_DATA, STP_PACKET_MARKED,
			  4, (u8 *)&header);
	if (sz <= 0)
		return sz;

	/* DATA */
	*(u16 *)(trc_hdr) = STM_MAKE_VERSION(0, 4);
	*(u16 *)(trc_hdr + 2) = STM_HEADER_MAGIC;
	*(u32 *)(trc_hdr + 4) = raw_smp_processor_id();
	*(u64 *)(trc_hdr + 8) = task_tgid_nr(get_current());
	sz = stm_data_write(data, m, c, false, trc_hdr, sizeof(trc_hdr));
	if (sz <= 0)
		return sz;

	sz = stm_data_write(data, m, c, false, buf, count);

	/* TAIL */
	if (sz > 0)
		data->packet(data, m, c, STP_PACKET_FLAG,
			STP_PACKET_TIMESTAMPED, 0, &nil);

	return sz;
}

static const struct stm_protocol_driver ost_pdrv = {
	.owner			= THIS_MODULE,
	.name			= "p_ost",
	.write			= ost_write,
	.policy_attr		= ost_t_policy_attrs,
	.output_open		= ost_output_open,
	.output_close		= ost_output_close,
	.policy_node_init	= ost_policy_node_init,
};

static int ost_stm_init(void)
{
	return stm_register_protocol(&ost_pdrv);
}

static void ost_stm_exit(void)
{
	stm_unregister_protocol(&ost_pdrv);
}

module_init(ost_stm_init);
module_exit(ost_stm_exit);

MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("MIPI Open System Trace STM framing protocol driver");
