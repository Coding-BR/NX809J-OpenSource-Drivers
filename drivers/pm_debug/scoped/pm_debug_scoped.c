// SPDX-License-Identifier: GPL-2.0-only
/*
 * Reconstruction from NX809J pm_debug.ko.
 * The scoped object supports emulation. The module wrapper adds registrations.
 */
#include <linux/build_bug.h>
#include <linux/netfilter.h>
#include <linux/rcupdate.h>
#include <linux/skbuff.h>
#include <net/sock.h>
#include <net/net_namespace.h>

static_assert(offsetof(struct nf_hook_state, sk) == 0x18);
static_assert(offsetof(struct sk_buff, len) == 0x70);
static_assert(offsetof(struct sk_buff, data_len) == 0x74);
static_assert(offsetof(struct sk_buff, protocol) == 0xb4);
static_assert(offsetof(struct sk_buff, data) == 0xe0);
static_assert(offsetof(struct sock, sk_state) == 0x12);

/* External visibility permits independent testing of the counters. */
int glink_count;
int qrtr_count;

bool can_glink_output(void)
{
	int count = glink_count;

	if (count > 0)
		glink_count = count - 1;
	return count > 0;
}

bool can_qrtr_output(void)
{
	int count = qrtr_count;

	if (count > 0)
		qrtr_count = count - 1;
	return count > 0;
}

noinline u32 get_uid_from_state(const struct nf_hook_state *state)
{
	struct sock *sk;
	u32 uid = 0;

	if (!state || !READ_ONCE(state->sk))
		return 0;

	rcu_read_lock();
	sk = READ_ONCE(state->sk);
	if (sk && sk_fullsock(sk))
		uid = __kuid_val(sock_i_uid(sk));
	rcu_read_unlock();
	return uid;
}

/* The kernel also defines an inline helper with this name. */
void *pm_debug_skb_header_pointer(const struct sk_buff *skb, unsigned int offset,
				 int length, void *buffer) __asm__("skb_header_pointer");

void *pm_debug_skb_header_pointer(const struct sk_buff *skb, unsigned int offset,
				 int length, void *buffer)
{
	if (length <= (int)(skb->len - (skb->data_len + offset)))
		return skb->data + offset;
	if (skb_copy_bits(skb, offset, buffer, length) < 0)
		return NULL;
	return buffer;
}

#include <linux/moduleparam.h>
#include <linux/module.h>
#include <linux/of.h>
#include <linux/of_address.h>
#include <linux/platform_device.h>
#include <linux/printk.h>
#include <linux/tracepoint.h>

/* Initial values observed in the stock module's data and BSS sections. */
int sleep_zswaod_state;
int forcetrigger_which;
int trigger_wakepercent = 80;
int time_nexttrigger = 120;
int time_screen_off = 180;
int time_screen_off_adsp = 60;
int time_screen_off_cdsp = 20;
int time_subsyswake = 120;
int time_subsyswake_adsp = 30;
int time_subsyswake_cdsp = 10;

#define PM_SIMPLE_SETTER(name, variable)					\
int param_set_##name(const char *value, const struct kernel_param *kp)	\
{									\
	int ret;							\
									\
	_printk(KERN_INFO "[PM_V] param_set_" #name " 0 " #variable "=%d\n",	\
		variable);						\
	ret = param_set_int(value, kp);					\
	_printk(KERN_INFO "[PM_V] param_set_" #name " 1 " #variable "=%d\n",	\
		variable);						\
	return ret;							\
}

int param_set_aod_state(const char *value, const struct kernel_param *kp)
{
	int ret;

	_printk(KERN_INFO "[PM_V] param_set_aod_state 0 sleep_zswaod_state=%d\n",
		sleep_zswaod_state);
	ret = param_set_int(value, kp);
	_printk(KERN_INFO "[PM_V] param_set_aod_state 1 sleep_zswaod_state=%d\n",
		sleep_zswaod_state);
	return ret;
}

PM_SIMPLE_SETTER(forcetrigger_which, forcetrigger_which)
PM_SIMPLE_SETTER(time_nexttrigger, time_nexttrigger)
PM_SIMPLE_SETTER(trigger_wakepercent, trigger_wakepercent)

#define PM_TIME_SETTER(name)						\
int param_set_##name(const char *value, const struct kernel_param *kp)	\
{									\
	int ret;							\
									\
	_printk(KERN_INFO "[PM_V] param_set_" #name " 0 " #name "=%d\n", name);\
	ret = param_set_int(value, kp);					\
	name##_adsp = name;						\
	name##_cdsp = name;						\
	_printk(KERN_INFO "[PM_V] param_set_" #name " 1 " #name "=%d\n", name);\
	return ret;							\
}

PM_TIME_SETTER(time_screen_off)
PM_TIME_SETTER(time_subsyswake)

/* Lifecycle callbacks also use the statistics recorder below. */
int mEnableRrecordFlag_ZTE;
u32 *zte_imem_ptr;
noinline void record_sleep_awake_time_vendor(int resume);

int zte_pm_debug_probe(struct platform_device *pdev)
{
	record_sleep_awake_time_vendor(1);
	if (zte_imem_ptr) {
		WRITE_ONCE(*zte_imem_ptr, 0);
		_printk(KERN_INFO "PM notify app resume\n");
	}
	_printk(KERN_INFO "PM notify app resume when %s \n", __func__);
	return 0;
}

void zte_pm_debug_remove(struct platform_device *pdev)
{
	_printk(KERN_INFO "PM notify remove %s \n", __func__);
}

int zte_pm_debug_suspend(struct device *dev)
{
	_printk(KERN_INFO "zte_pm_debug_suspend\n");
	glink_count = 3;
	qrtr_count = 3;
	if (mEnableRrecordFlag_ZTE) {
		record_sleep_awake_time_vendor(0);
		if (zte_imem_ptr)
			WRITE_ONCE(*zte_imem_ptr, 0xaa);
	}
	return 0;
}

int zte_pm_debug_resume(struct device *dev)
{
	_printk(KERN_INFO "zte_pm_debug_resume\n");
	glink_count = 0;
	if (mEnableRrecordFlag_ZTE) {
		record_sleep_awake_time_vendor(1);
		if (!zte_imem_ptr)
			return 0;
		WRITE_ONCE(*zte_imem_ptr, 0);
		_printk(KERN_INFO "PM notify app resume\n");
	} else {
		_printk(KERN_INFO "[PM_V]: not enable to record zte_pm_debug_resume vendor!\n");
	}
	return 0;
}

/* Packet filters are defined below the rate limiter. */
extern void packet_v4_filter(struct sk_buff *skb, const struct nf_hook_state *state,
			     int incoming);
extern void packet_v6_filter(struct sk_buff *skb, const struct nf_hook_state *state,
			     int incoming);

#define PM_PACKET_WRAPPER(version, direction, incoming)				\
unsigned int packet_##version##_##direction##_filter(void *priv,			\
		struct sk_buff *skb, const struct nf_hook_state *state)		\
{										\
	packet_##version##_filter(skb, state, incoming);				\
	return NF_ACCEPT;							\
}

PM_PACKET_WRAPPER(v4, in, 1)
PM_PACKET_WRAPPER(v4, out, 0)
PM_PACKET_WRAPPER(v6, in, 1)
PM_PACKET_WRAPPER(v6, out, 0)

static const struct nf_hook_ops packet_in_nf_ops[] = {
	{ .hook = packet_v4_in_filter, .pf = NFPROTO_IPV4,
	  .hooknum = NF_INET_LOCAL_IN, .priority = INT_MIN },
	{ .hook = packet_v6_in_filter, .pf = NFPROTO_IPV6,
	  .hooknum = NF_INET_LOCAL_IN, .priority = INT_MIN },
};
static const struct nf_hook_ops packet_out_nf_ops[] = {
	{ .hook = packet_v4_out_filter, .pf = NFPROTO_IPV4,
	  .hooknum = NF_INET_LOCAL_OUT, .priority = INT_MIN },
	{ .hook = packet_v6_out_filter, .pf = NFPROTO_IPV6,
	  .hooknum = NF_INET_LOCAL_OUT, .priority = INT_MIN },
};

int tcp_output_debug;
u8 gIsNfNetHookRegistered;

int notify_tcp_param_change(const char *value, const struct kernel_param *kp)
{
	int ret = param_set_int(value, kp);
	int enabled;

	if (ret)
		return -1;
	enabled = tcp_output_debug;
	if (!enabled) {
		_printk(KERN_INFO "tcp debug disable, call nf_unregister_net_hooks");
		if (gIsNfNetHookRegistered != 1)
			return 0;
		nf_unregister_net_hooks(&init_net, packet_in_nf_ops, 2);
		nf_unregister_net_hooks(&init_net, packet_out_nf_ops, 2);
	} else {
		_printk(KERN_INFO "tcp debug enable, call nf_register_net_hooks");
		if (gIsNfNetHookRegistered & 1)
			return 0;
		nf_register_net_hooks(&init_net, packet_in_nf_ops, 2);
		nf_register_net_hooks(&init_net, packet_out_nf_ops, 2);
	}
	gIsNfNetHookRegistered = !!enabled;
	return 0;
}

int pm_modem_sleep_time_show(char *buf, const struct kernel_param *kp)
{
	u32 value;

	if (!zte_imem_ptr) {
		_printk(KERN_ERR "zte_imem_ptr is null,pm_modem_sleep_time_get return\n");
		return 0;
	}
	value = READ_ONCE(zte_imem_ptr[1]);
	_printk(KERN_INFO "[PM_V] get modemsleeptime %d\n", value);
	return snprintf(buf, 8, "%d", value / 1000);
}

int pm_modem_awake_time_show(char *buf, const struct kernel_param *kp)
{
	u32 value;

	if (!zte_imem_ptr) {
		_printk(KERN_ERR "zte_imem_ptr is null,modemawaketime return\n");
		return 0;
	}
	value = READ_ONCE(zte_imem_ptr[2]);
	_printk(KERN_INFO "[PM_V] get modemawaketime %d\n", value);
	return snprintf(buf, 8, "%d", value / 1000);
}

int pm_modem_sleep_or_awake_show(char *buf, const struct kernel_param *kp)
{
	u32 value;

	if (!zte_imem_ptr) {
		_printk(KERN_ERR "zte_imem_ptr is null,pm_modem_sleep_or_awake_get return\n");
		return 0;
	}
	value = READ_ONCE(zte_imem_ptr[3]);
	_printk(KERN_INFO "[PM_V] get modemsleep_or_awake %d,\n", value);
	return snprintf(buf, 8, "%d", value);
}

int pm_modem_phys_link_time_show(char *buf, const struct kernel_param *kp)
{
	u32 value;

	if (!zte_imem_ptr) {
		_printk(KERN_ERR "zte_imem_ptr is null,pm_modem_phys_link_time_get return\n");
		return 0;
	}
	value = READ_ONCE(zte_imem_ptr[4]);
	_printk(KERN_INFO "[PM_V] get physlinktime %d\n", value);
	return snprintf(buf, 8, "%d", value);
}

#include <linux/string.h>

extern noinline void pm_subsystems_resume_suspend(unsigned long resume);

void clk_debug_suspend_trace_probe(void *data, const char *action, int value,
				   bool start)
{
	if (value <= 0)
		return;

	if (start & 1) {
		if (!strcmp("machine_suspend", action)) {
			glink_count = 3;
			qrtr_count = 3;
			record_sleep_awake_time_vendor(0);
			if (zte_imem_ptr)
				WRITE_ONCE(*zte_imem_ptr, 0xaa);
			pm_subsystems_resume_suspend(0);
		}
	} else if (!strcmp("dpm_resume", action)) {
		glink_count = 0;
		record_sleep_awake_time_vendor(1);
		if (zte_imem_ptr) {
			WRITE_ONCE(*zte_imem_ptr, 0);
			_printk(KERN_INFO "PM notify app resume\n");
		}
		pm_subsystems_resume_suspend(1);
	}
}

#include <linux/atomic.h>
#include <linux/timekeeping.h>

int glastUid;
s64 glastTime;
int glastPort;
int glastDataDirect;
atomic_t gpacketCount = ATOMIC_INIT(0);

bool can_print_packet(int uid, int port, int direction)
{
	s64 now;
	int count;

	if (tcp_output_debug != 3)
		return true;

	now = ktime_get_real_seconds();
	if (glastUid != uid && uid != 1000 && uid != 0) {
		glastUid = uid;
		glastTime = now;
		glastPort = 0;
		glastDataDirect = 0;
		atomic_set(&gpacketCount, 0);
		return true;
	}

	if ((s64)((u64)now - (u64)glastTime) > 1) {
		glastPort = 0;
		glastDataDirect = 0;
		glastTime = now;
		atomic_set(&gpacketCount, 0);
		return true;
	}

	if (glastPort == port && glastDataDirect == direction)
		return false;

	glastPort = port;
	glastDataDirect = direction;
	count = atomic_inc_return(&gpacketCount);
	return count < 4;
}

static const char * const pm_debug_direction[] = { "[SEND]", "[RECV]" };
static const char * const pm_debug_arrow[] = { "-->", "<--" };

static u16 pm_debug_be16(const u8 *p)
{
	return ((u16)p[0] << 8) | p[1];
}

static void pm_debug_ports(const u8 *header, int direction, u16 *local, u16 *remote)
{
	*local = pm_debug_be16(header + (direction ? 2 : 0));
	*remote = pm_debug_be16(header + (direction ? 0 : 2));
}

noinline void packet_v4_filter(struct sk_buff *skb, const struct nf_hook_state *state,
			       int direction)
{
	u8 ip_buf[20], transport_buf[20];
	const u8 *ip, *transport;
	u32 local, remote, uid, offset;
	u16 local_port, remote_port;
	const char *protocol;
	int needed;

	if (!skb || !(tcp_output_debug & 1) || skb->protocol != htons(ETH_P_IP) ||
	    skb->len < 20)
		return;
	ip = pm_debug_skb_header_pointer(skb, 0, sizeof(ip_buf), ip_buf);
	if (!ip || (ip[0] & 0xf0) != 0x40 || (ip[0] & 0x0f) < 5)
		return;
	offset = (ip[0] & 0x0f) * 4;
	if (skb->len < offset)
		return;
	memcpy(&local, ip + (direction ? 16 : 12), sizeof(local));
	memcpy(&remote, ip + (direction ? 12 : 16), sizeof(remote));
	if (!remote || (remote & 0xff) == 0x7f)
		return;
	if (ip[9] != IPPROTO_ICMP && ip[9] != IPPROTO_UDP && ip[9] != IPPROTO_TCP) {
		if ((unsigned int)direction > 1)
			__builtin_trap();
		_printk(KERN_INFO "[IP] %s uid = %d, len=%d, (%pI4 %s %pI4)\n",
			pm_debug_direction[direction], 0, pm_debug_be16(ip + 2),
			&local, pm_debug_arrow[direction], &remote);
		return;
	}
	needed = ip[9] == IPPROTO_TCP ? 20 : 8;
	if (skb->len < offset + needed)
		return;
	transport = pm_debug_skb_header_pointer(skb, offset, needed, transport_buf);
	if (!transport)
		return;
	uid = get_uid_from_state(state);
	if (ip[9] == IPPROTO_ICMP) {
		if ((unsigned int)direction > 1)
			__builtin_trap();
		_printk(KERN_INFO "[IP] %s %s uid = %d, len=%d, (%pI4 %s %pI4), T: %u, C: %u\n",
			"[ICMP]", pm_debug_direction[direction], uid, pm_debug_be16(ip + 2),
			&local, pm_debug_arrow[direction], &remote, transport[0], transport[1]);
		return;
	}
	if ((unsigned int)direction > 1)
		__builtin_trap();
	pm_debug_ports(transport, direction, &local_port, &remote_port);
	if (!can_print_packet(uid, remote_port, direction))
		return;
	protocol = ip[9] == IPPROTO_TCP ? "[TCP]" : "[UDP]";
	_printk(KERN_INFO "[IP] %s %s uid = %d, len=%d, (%pI4:%hu %s %pI4:%hu)\n",
		protocol, pm_debug_direction[direction], uid, pm_debug_be16(ip + 2),
		&local, local_port, pm_debug_arrow[direction], &remote, remote_port);
}

noinline void packet_v6_filter(struct sk_buff *skb, const struct nf_hook_state *state,
			       int direction)
{
	u8 ip_buf[40], transport_buf[20];
	struct in6_addr local, remote;
	const u8 *ip, *transport, *r;
	u32 uid;
	u16 local_port, remote_port;
	const char *protocol;
	int i, needed;
	bool empty = true, mapped = true;

	if (!skb || !(tcp_output_debug & 2) || skb->protocol != htons(ETH_P_IPV6) ||
	    skb->len < 40)
		return;
	ip = pm_debug_skb_header_pointer(skb, 0, sizeof(ip_buf), ip_buf);
	if (!ip || (ip[0] & 0xf0) != 0x60)
		return;
	memcpy(&local, ip + (direction ? 24 : 8), sizeof(local));
	memcpy(&remote, ip + (direction ? 8 : 24), sizeof(remote));
	r = (const u8 *)&remote;
	for (i = 0; i < 15; i++)
		if (r[i])
			empty = false;
	if (!(r[15] & 0xfe) && empty)
		return;
	for (i = 0; i < 10; i++)
		if (r[i])
			mapped = false;
	if (mapped && r[10] == 0xff && r[11] == 0xff && r[15] == 0x7f)
		return;
	if (ip[6] != IPPROTO_ICMPV6 && ip[6] != IPPROTO_UDP && ip[6] != IPPROTO_TCP) {
		if ((unsigned int)direction > 1)
			__builtin_trap();
		_printk(KERN_INFO "[IPV6] %s uid = %d, len=%d, (%pI6 %s %pI6)\n",
			pm_debug_direction[direction], 0, pm_debug_be16(ip + 4),
			&local, pm_debug_arrow[direction], &remote);
		return;
	}
	needed = ip[6] == IPPROTO_TCP ? 20 : 8;
	if (skb->len < 40 + needed)
		return;
	transport = pm_debug_skb_header_pointer(skb, 40, needed, transport_buf);
	if (!transport)
		return;
	uid = get_uid_from_state(state);
	if ((unsigned int)direction > 1)
		__builtin_trap();
	if (ip[6] == IPPROTO_ICMPV6) {
		_printk(KERN_INFO "[IPV6] %s %s uid = %d, len=%d, (%pI6 %s %pI6), T: %u, C: %u\n",
			"[ICMP]", pm_debug_direction[direction], uid, pm_debug_be16(ip + 4),
			&local, pm_debug_arrow[direction], &remote, transport[0], transport[1]);
		return;
	}
	pm_debug_ports(transport, direction, &local_port, &remote_port);
	if (!can_print_packet(uid, remote_port, direction))
		return;
	protocol = ip[6] == IPPROTO_TCP ? "[TCP]" : "[UDP]";
	_printk(KERN_INFO "[IPV6] %s %s uid = %d, len=%d, (%pI6:%hu %s %pI6:%hu)\n",
		protocol, pm_debug_direction[direction], uid, pm_debug_be16(ip + 4),
		&local, local_port, pm_debug_arrow[direction], &remote, remote_port);
}

#include <clocksource/arm_arch_timer.h>
#include <linux/err.h>
#include <linux/soc/qcom/smem.h>

/* The table is populated by pm_subsystems_init in the full driver. */
struct pm_debug_subsystem {
	const char *name;
	u32 item;
	u32 host;
	int enabled;
	u32 reserved_14;
	u64 suspend_time;
	u64 resume_time;
	u64 reserved_28;
};

struct pm_debug_smem_stat {
	u32 type;
	u32 count;
	u64 entered;
	u64 exited;
	u64 accumulated;
};

static_assert(sizeof(struct pm_debug_subsystem) == 0x30);
static_assert(offsetof(struct pm_debug_subsystem, enabled) == 0x10);
static_assert(offsetof(struct pm_debug_subsystem, suspend_time) == 0x18);
static_assert(offsetof(struct pm_debug_subsystem, resume_time) == 0x20);
static_assert(offsetof(struct pm_debug_smem_stat, entered) == 0x08);
static_assert(offsetof(struct pm_debug_smem_stat, exited) == 0x10);
static_assert(offsetof(struct pm_debug_smem_stat, accumulated) == 0x18);

struct pm_debug_subsystem subsystems_zte[20];
u8 zsw_getsmem_error;
u64 Ap_sleepcounter_time_thistime;

int sleep_zswscnoff_state;
int sleep_zswresumeparam_mask;
int zswsceenoff_state;
u64 zswscreenoffcounter_startpoint;
u64 zswscreenoffcounter_time;
u64 screenofftime_startpoint;
u64 screenofftime_endpoint;
u64 screenofftime_delta;
int sleep_zswsubsys_flag;
u64 zswtrigercrashtime_start;

int param_set_sleep_zswscnoff_state(const char *value, const struct kernel_param *kp)
{
	int previous = sleep_zswscnoff_state;
	int ret, off;
	u64 now, counter;

	_printk(KERN_INFO "[PM_V] param_set_sleep_zswscnoff_state 0 sleep_zswscnoff_state=%d\n",
		previous);
	ret = param_set_int(value, kp);
	_printk(KERN_INFO "[PM_V] param_set_sleep_zswscnoff_state 1 sleep_zswscnoff_state=%d\n",
		sleep_zswscnoff_state);
	if (sleep_zswscnoff_state == 3) {
		sleep_zswresumeparam_mask = 99;
		sleep_zswscnoff_state = previous;
		_printk(KERN_INFO "[PM_V] param_set_sleep_zswscnoff_state rest sleep_zswresumeparam_mask=%d\n",
			sleep_zswresumeparam_mask);
		return ret;
	}
	off = !!sleep_zswscnoff_state;
	if (zswsceenoff_state == off) {
		_printk(KERN_INFO "[PM_V] update_screenoff_time return lcdoff=%d zswsceenoff_state=%d \n",
			zswsceenoff_state, zswsceenoff_state);
		return ret;
	}
	zswsceenoff_state = off;
	counter = arch_timer_read_counter();
	if (sleep_zswscnoff_state == 0) {
		if (counter > zswscreenoffcounter_startpoint)
			zswscreenoffcounter_time = counter - zswscreenoffcounter_startpoint;
		_printk(KERN_INFO "[PM_V] turn LCD off=%d scroffcountertime=%llu, curentcounter=%llu\n",
			off, zswscreenoffcounter_time, counter);
		now = ktime_get_real_seconds();
		if (now > screenofftime_startpoint)
			screenofftime_delta = now - screenofftime_startpoint;
		screenofftime_endpoint = now;
		_printk(KERN_INFO "[PM_V] turn LCD off=%d scrofftime=%llu, curenttime=%llu\n",
			off, screenofftime_delta, now);
	} else {
		zswscreenoffcounter_startpoint = counter;
		zswscreenoffcounter_time = 0;
		screenofftime_delta = 0;
		now = ktime_get_real_seconds();
		screenofftime_endpoint = 0;
		screenofftime_startpoint = now;
		_printk(KERN_INFO "[PM_V] turn LCD off=%d counter_startpoint=%llu, time_startpoint=%llu\n",
			off, counter, now);
	}
	return ret;
}

/* SMEM item and host pairs and the eight requested names are from the
 * stock module's relocated read-only data. Unmatched names leave their
 * corresponding entries untouched.
 */
static const struct {
	const char *name;
	u32 item;
	u32 host;
} pm_debug_subsystem_descriptors[] = {
	{ "modem", 605, 1 }, { "wpss", 605, 13 },
	{ "adsp", 606, 2 }, { "adsp_island", 613, 2 },
	{ "cdsp", 607, 5 }, { "slpi", 608, 3 },
	{ "slpi_island", 613, 3 }, { "gpu", 609, 0 },
	{ "display", 610, 0 }, { "apss", 631, U32_MAX },
};

static const char * const pm_debug_requested_subsystems[] = {
	"modem", "adsp", "adsp_island", "cdsp", "apss",
	"null", "null", "null",
};

noinline void pm_subsystems_init(void)
{
	int i, j;

	_printk(KERN_INFO "pm_subsystems_init init start\n");
	_printk(KERN_INFO "pm_subsystems_init %d, %d\n", 8, 8);
	for (i = 0; i < ARRAY_SIZE(pm_debug_requested_subsystems); i++) {
		for (j = 0; j < ARRAY_SIZE(pm_debug_subsystem_descriptors); j++) {
			struct pm_debug_subsystem *sub = &subsystems_zte[i];

			if (strcmp(pm_debug_subsystem_descriptors[j].name,
				   pm_debug_requested_subsystems[i]))
				continue;
			sub->name = pm_debug_subsystem_descriptors[j].name;
			sub->item = pm_debug_subsystem_descriptors[j].item;
			sub->host = pm_debug_subsystem_descriptors[j].host;
			sub->enabled = 1;
			break;
		}
	}
}

static bool pm_debug_read_smem(const struct pm_debug_subsystem *sub, u64 *value)
{
	const struct pm_debug_smem_stat *stat = qcom_smem_get(sub->host, sub->item, NULL);

	if (IS_ERR(stat))
		return false;
	*value = stat->accumulated;
	if (stat->exited < stat->entered)
		*value = arch_timer_read_counter() + *value - stat->entered;
	return true;
}

void zsw_pm_record_suspend_stats(void)
{
	int i;

	for (i = 0; i < ARRAY_SIZE(subsystems_zte); i++) {
		struct pm_debug_subsystem *sub = &subsystems_zte[i];
		u64 value;

		if (sub->enabled != 1)
			continue;
		if (!pm_debug_read_smem(sub, &value)) {
			zsw_getsmem_error = 1;
			_printk(KERN_INFO "[PM_V] zsw_pm_record_suspend_stats error \n");
			return;
		}
		sub->suspend_time = value;
	}
}

void zsw_pm_record_resume_stats(void)
{
	int i;

	for (i = 0; i < ARRAY_SIZE(subsystems_zte); i++) {
		struct pm_debug_subsystem *sub = &subsystems_zte[i];
		u64 value;

		if (sub->enabled != 1)
			continue;
		if (!pm_debug_read_smem(sub, &value)) {
			zsw_getsmem_error = 1;
			_printk(KERN_INFO "[PM_V] zsw_pm_record_resume_stats error \n");
			return;
		}
		sub->resume_time = value;
		if (!strcmp(sub->name, "apss"))
			Ap_sleepcounter_time_thistime = value >= sub->suspend_time ?
				value - sub->suspend_time : 0;
	}
}

/* Threshold multiplication in the stock ARM64 code is a signed 32-bit
 * multiplication followed by sign extension.
 */
static u64 pm_debug_minutes(int minutes)
{
	return (u64)(s64)(s32)((u32)minutes * 60U);
}

noinline void zsw_pm_resume_calculate_wakepercent(void)
{
	static const u32 force_flags[] = { 1, 2, 8, 4, 8, 8, 8, 8 };
	bool new_trigger = false;
	int i;

	if (zsw_getsmem_error == 1) {
		_printk(KERN_INFO "[PM_V] zsw_pm_resume_calculate_wakepercent zsw_getsmem_error\n");
		return;
	}
	if (!screenofftime_startpoint || screenofftime_endpoint) {
		screenofftime_delta = 0;
	} else {
		u64 now = ktime_get_real_seconds();
		u64 old_delta = screenofftime_delta;

		screenofftime_delta = now - screenofftime_startpoint;
		if (now <= screenofftime_startpoint) {
			screenofftime_delta = 0;
			_printk(KERN_INFO "[PM_V] calculate_wakepercent resume time decrease reset\n");
		}
		if (old_delta + 3600 < screenofftime_delta) {
			screenofftime_delta = 0;
			screenofftime_startpoint = now;
			_printk(KERN_INFO "[PM_V] calculate_wakepercent resume time interval too long reset\n");
		}
		_printk(KERN_INFO "[PM_V] calculate_wakepercent record scr off timezone time delta \n");
	}
	_printk(KERN_INFO "[PM_V] calculate_wakepercent timezone new1 screenofftime_delta=%llu \n",
		screenofftime_delta);
	sleep_zswsubsys_flag = 0;
	sleep_zswresumeparam_mask = 99;
	for (i = 0; i < ARRAY_SIZE(subsystems_zte); i++) {
		struct pm_debug_subsystem *sub = &subsystems_zte[i];
		u64 delta, elapsed = 0;
		u32 percent = 0;
		int *wake_limit, *screen_limit;

		if (sub->enabled != 1)
			continue;
		delta = sub->resume_time >= sub->suspend_time ?
			sub->resume_time - sub->suspend_time : 0;
		if (sub->resume_time && Ap_sleepcounter_time_thistime &&
		    delta < Ap_sleepcounter_time_thistime)
			percent = 100U - (u32)((delta * 100U) / Ap_sleepcounter_time_thistime);
		if (zsw_getsmem_error == 1)
			goto report;
		if ((u32)trigger_wakepercent > 100)
			trigger_wakepercent = 80;
		if (percent > (u32)trigger_wakepercent || forcetrigger_which > 0) {
			u64 now;

			if (!sub->reserved_28) {
				sub->reserved_28 = ktime_get_real_seconds();
				goto report;
			}
			if (time_screen_off < 1)
				time_screen_off = 1;
			now = ktime_get_real_seconds();
			if (now >= sub->reserved_28)
				elapsed = now - sub->reserved_28;
			if (!strcmp(sub->name, "adsp")) {
				wake_limit = &time_subsyswake_adsp;
				screen_limit = &time_screen_off_adsp;
			} else if (!strcmp(sub->name, "cdsp")) {
				wake_limit = &time_subsyswake_cdsp;
				screen_limit = &time_screen_off_cdsp;
			} else {
				wake_limit = &time_subsyswake;
				screen_limit = &time_screen_off;
			}
			if (pm_debug_minutes(*screen_limit) < screenofftime_delta) {
				int wake_minutes = *wake_limit;

				if (time_subsyswake < 1)
					time_subsyswake = 1;
				if (pm_debug_minutes(wake_minutes) < elapsed) {
					sub->reserved_28 = 0;
				} else if (forcetrigger_which <= 0) {
					goto report;
				}
				if (forcetrigger_which > 0)
					_printk(KERN_INFO "[PM_V] calculate_wakepercent forcetrigger_which=%d\n",
						forcetrigger_which);
				if (!zswtrigercrashtime_start) {
					now = ktime_get_real_seconds();
					zswtrigercrashtime_start = now;
					_printk(KERN_INFO "[PM_V] calculate_wakepercent a zswtrigercrashtime_delta=%llu start=%llu\n",
						0ULL, now);
				} else {
					u64 trigger_delta;

					now = ktime_get_real_seconds();
					trigger_delta = now >= zswtrigercrashtime_start ?
						now - zswtrigercrashtime_start : 0;
					if (time_nexttrigger < 1)
						time_nexttrigger = 1;
					_printk(KERN_INFO "[PM_V] calculate_wakepercent zswtrigercrashtime_delta=%llu start=%llu\n",
						trigger_delta, zswtrigercrashtime_start);
					if (pm_debug_minutes(time_nexttrigger) >= trigger_delta && !new_trigger)
						goto report;
				}
				sleep_zswresumeparam_mask = 99;
				if (forcetrigger_which > 0) {
					if (forcetrigger_which < 9 &&
					    ((0x8bU >> (forcetrigger_which - 1)) & 1U))
						sleep_zswsubsys_flag |= force_flags[forcetrigger_which - 1];
					_printk(KERN_INFO "[PM_V] calculate_wakepercent test sleep_zswsubsys_flag=%d modem=%d adsp=%d slpi=%d cdsp=%d aod=%d forcetrigger_which=%d\n",
						sleep_zswsubsys_flag, sleep_zswsubsys_flag & 1,
						sleep_zswsubsys_flag & 2, sleep_zswsubsys_flag & 4,
						sleep_zswsubsys_flag & 8, sleep_zswaod_state, forcetrigger_which);
					new_trigger = true;
					goto finish;
				}
				if (!strcmp(sub->name, "cdsp"))
					sleep_zswsubsys_flag |= 8;
				if (!strcmp(sub->name, "slpi"))
					sleep_zswsubsys_flag |= 4;
				if (!strcmp(sub->name, "adsp"))
					sleep_zswsubsys_flag |= 2;
				if (!strcmp(sub->name, "modem"))
					sleep_zswsubsys_flag |= 1;
				new_trigger = true;
			}
		} else if (Ap_sleepcounter_time_thistime) {
			sub->reserved_28 = 0;
		}
report:
		_printk(KERN_INFO "[PM_V] calculate_wakepercent 1 delta=%llu subsys_delta=%llu s percent_wake=%u name=%s Ap_sleep=%llu subsys_flag=%d, mask=%d\n",
			delta, elapsed, percent, sub->name, Ap_sleepcounter_time_thistime,
			sleep_zswsubsys_flag, sleep_zswresumeparam_mask);
	}
finish:
	if (new_trigger)
		zswtrigercrashtime_start = (u64)ktime_get_real_seconds() + 1;
	if (sleep_zswsubsys_flag & 1) {
		if (!(sleep_zswsubsys_flag & 2)) {
			_printk(KERN_INFO "[PM_V] calculate_wakepercent a modem crash sleep_zswsubsys_flag=%d\n",
				sleep_zswsubsys_flag);
			sleep_zswsubsys_flag = 0;
			sleep_zswresumeparam_mask = 1;
		}
		if (!(sleep_zswsubsys_flag & 4)) {
			_printk(KERN_INFO "[PM_V] calculate_wakepercent s modem crash sleep_zswsubsys_flag=%d\n",
				sleep_zswsubsys_flag);
			sleep_zswsubsys_flag = 0;
			sleep_zswresumeparam_mask = 1;
		}
	}
	if (sleep_zswaod_state == 1) {
		if ((sleep_zswsubsys_flag & 3) == 2) {
			_printk(KERN_INFO "[PM_V] calculate_wakepercent adsp crash sleep_zswsubsys_flag=%d\n",
				sleep_zswsubsys_flag);
			sleep_zswresumeparam_mask = 2;
			sleep_zswsubsys_flag = 0;
			return;
		}
		if ((sleep_zswsubsys_flag & 5) == 4) {
			_printk(KERN_INFO "[PM_V] calculate_wakepercent slpi crash sleep_zswsubsys_flag=%d\n",
				sleep_zswsubsys_flag);
			sleep_zswresumeparam_mask = 3;
			sleep_zswsubsys_flag = 0;
			return;
		}
	}
	if (sleep_zswsubsys_flag & 8) {
		_printk(KERN_INFO "[PM_V] calculate_wakepercent cdsp not triiger crash sleep_zswsubsys_flag=%d\n",
			sleep_zswsubsys_flag);
		sleep_zswsubsys_flag = 0;
		sleep_zswresumeparam_mask = 4;
	}
}

noinline void pm_subsystems_resume_suspend(unsigned long resume)
{
	if (resume & 1) {
		_printk(KERN_INFO "[PM_V] zsw_pm_debug_resume new 1\n");
		zsw_pm_record_resume_stats();
		zsw_pm_resume_calculate_wakepercent();
	} else {
		_printk(KERN_INFO "[PM_V] zsw_pm_debug_suspend new 1\n");
		zsw_pm_record_suspend_stats();
	}
}

/* The stock OF match table has one compatible string and a terminator. */
static const struct of_device_id zte_pm_debug_table[2] = {
	{ .compatible = "zte_pm_debug_vendor" },
	{ }
};
static const struct dev_pm_ops zte_pm_debug_ops = {
	.suspend = zte_pm_debug_suspend,
	.resume = zte_pm_debug_resume,
};
static struct platform_driver zte_pm_debug_driver = {
	.probe = zte_pm_debug_probe,
	.remove = zte_pm_debug_remove,
	.driver = {
		.name = "zte_pm_debug_vendor",
		.owner = THIS_MODULE,
		.of_match_table = zte_pm_debug_table,
		.pm = &zte_pm_debug_ops,
	},
};
static u8 zte_pm_debug_vendor_init_registered __asm__("zte_pm_debug_vendor_init.registered");
extern struct tracepoint __tracepoint_suspend_resume;

int zte_pm_debug_vendor_init(void)
{
	struct device_node *node;

	if (zte_pm_debug_vendor_init_registered & 1)
		return 0;
	zte_pm_debug_vendor_init_registered = 1;
	_printk(KERN_INFO "%s: msm-vendor-imem-pm-count-time\n", "zte_pm_debug_vendor_init");
	node = of_find_compatible_node(NULL, NULL, "qcom,msm-vendor-imem-pm-count-time");
	if (!node) {
		_printk(KERN_ERR "unable to find DT imem msm-imem-pm-count-time node\n");
	} else {
		zte_imem_ptr = (u32 __force *)of_iomap(node, 0);
		if (!zte_imem_ptr)
			_printk(KERN_ERR "unable to map imem golden copyoffset\n");
	}
	tracepoint_probe_register(&__tracepoint_suspend_resume, clk_debug_suspend_trace_probe, NULL);
	if (tcp_output_debug && !(gIsNfNetHookRegistered & 1)) {
		nf_register_net_hooks(&init_net, packet_in_nf_ops, 2);
		nf_register_net_hooks(&init_net, packet_out_nf_ops, 2);
		gIsNfNetHookRegistered = 1;
	}
	pm_subsystems_init();
	return platform_driver_register(&zte_pm_debug_driver);
}

int init_module(void) __attribute__((alias("zte_pm_debug_vendor_init")));

void cleanup_module(void)
{
	platform_driver_unregister(&zte_pm_debug_driver);
}

#include <linux/rtc.h>
#include <linux/time.h>

/* Preserve the stock symbol names for state comparison in the emulator. */
#define PM_RECORD_FIELD(type, name) \
	type record_##name __asm__("record_sleep_awake_time_vendor." #name)
PM_RECORD_FIELD(u32, amss_sleep_time_ms);
PM_RECORD_FIELD(u32, amss_awake_time_ms);
PM_RECORD_FIELD(u32, amss_current_sleep_or_awake_previous);
PM_RECORD_FIELD(u32, amss_physlink_current_total_time_s);
PM_RECORD_FIELD(u32, amss_physlink_last_total_time_s);
PM_RECORD_FIELD(u8, record_firsttime);
PM_RECORD_FIELD(u8, record_firsttime_modem);
PM_RECORD_FIELD(u8, sleep_success_flag);
PM_RECORD_FIELD(u32, time_app_total_awake_s);
PM_RECORD_FIELD(u32, time_app_total_sleep_s);
PM_RECORD_FIELD(u32, time_lcdon_total_s);
PM_RECORD_FIELD(u32, time_modem_firsttime_awake_s);
PM_RECORD_FIELD(u32, time_modem_firsttime_sleep_s);

struct timespec64 time_updated_when_sleep_awake;
u32 kernel_sleep_count;

noinline void record_sleep_awake_time_vendor(int resume)
{
	struct timespec64 now;
	struct rtc_time tm;
	u32 duration, sleep_ms, previous_awake, physical, previous_physical;
	u32 previous_state, state, modem_wake, sleep_delta, percent = 0;
	u64 seconds;
	const char *method;

	ktime_get_coarse_real_ts64(&now);
	rtc_time64_to_tm((u32)now.tv_sec - (u32)sys_tz.tz_minuteswest * 60U, &tm);
	_printk(KERN_INFO "[PM_V] Current time: [%02d:%02d:%02d.%03lu]\n",
		tm.tm_hour, tm.tm_min, tm.tm_sec, (unsigned long)(now.tv_nsec / 1000000));
	duration = ((u32)now.tv_sec - (u32)time_updated_when_sleep_awake.tv_sec) * 1000U +
		(u32)(now.tv_nsec / 1000000) -
		(u32)(time_updated_when_sleep_awake.tv_nsec / 1000000);
	seconds = duration / 1000;
	if ((resume & 1) && !(record_sleep_success_flag & 1)) {
		_printk(KERN_INFO "[PM_V] app resume due to fail to suspend\n");
		return;
	}
	record_sleep_success_flag = !(resume & 1);
	if (!zte_imem_ptr) {
		_printk(KERN_ERR "zte_imem_ptr is null,pm_modem_sleep_time_get return\n");
		sleep_ms = 0;
	} else {
		sleep_ms = READ_ONCE(zte_imem_ptr[1]);
		_printk(KERN_INFO "[PM_V] get modemsleeptime %d\n", sleep_ms);
	}
	previous_awake = record_amss_awake_time_ms;
	sleep_delta = sleep_ms - record_amss_sleep_time_ms;
	record_amss_sleep_time_ms = sleep_ms;
	if (!zte_imem_ptr) {
		_printk(KERN_ERR "zte_imem_ptr is null,pm_modem_awake_time_get return\n");
		state = 0;
		record_amss_awake_time_ms = 0;
		_printk(KERN_ERR "zte_imem_ptr is null,pm_modem_phys_link_time_get return\n");
		physical = 0;
	} else {
		state = READ_ONCE(zte_imem_ptr[3]);
		_printk(KERN_INFO "[PM_V] get modemawaketime %d,current_sleep=%d\n",
			READ_ONCE(zte_imem_ptr[2]), state);
		record_amss_awake_time_ms = READ_ONCE(zte_imem_ptr[2]);
		_printk(KERN_INFO "[PM_V] get physlinktime %d\n", READ_ONCE(zte_imem_ptr[4]));
		physical = READ_ONCE(zte_imem_ptr[4]);
	}
	previous_state = record_amss_current_sleep_or_awake_previous;
	previous_physical = record_amss_physlink_last_total_time_s;
	record_amss_physlink_current_total_time_s = physical;
	record_amss_physlink_last_total_time_s = physical;
	if (!previous_state && !state) {
		modem_wake = record_amss_awake_time_ms - previous_awake;
		if (modem_wake < 100 && duration > 5000)
			_printk(KERN_INFO "[PM_V] offline mode\n");
	} else {
		if (state == 4)
			_printk(KERN_INFO "[PM_V] modem not enter sleep yet\n");
		modem_wake = duration - sleep_delta;
	}
	if (duration + 1U)
		percent = (modem_wake * 1000U) / (duration + 1U);
	method = previous_state || state ? "from sleep_time" : "get_directly ";
	if (!(resume & 1)) {
		if (record_record_firsttime == 1)
			record_time_app_total_awake_s += (u32)seconds;
		record_record_firsttime = 1;
		_printk(KERN_INFO "[PM_V] APP wake for %6d.%03d s, lcd on for %5d s %3d %%\n",
			(u32)seconds, duration % 1000, 0, 0);
		_printk(KERN_INFO "[PM_V] modem wake for %10d ms(%s) %4d %%o,modem sleep for %10d --%d%d\n",
			modem_wake, method, percent, sleep_delta,
			previous_state, state);
		_printk(KERN_INFO "[PM_V] modem_phys_link_total_time %4d min %4d s\n",
			physical / 60, physical % 60);
		_printk(KERN_INFO "[PM_V] deta_physlink_s %4d min %4d s during app wake\n",
			(physical - previous_physical) / 60, (physical - previous_physical) % 60);
	} else {
		record_time_app_total_sleep_s += duration / 1000;
		if (record_record_firsttime_modem != 1) {
			record_time_modem_firsttime_sleep_s = record_amss_sleep_time_ms / 1000;
			record_record_firsttime_modem = 1;
			record_time_modem_firsttime_awake_s = modem_wake / 1000;
		}
		_printk(KERN_INFO "[PM_V] modem total sleep: %d s,modem total awake %d s\n",
			record_amss_sleep_time_ms / 1000 - record_time_modem_firsttime_sleep_s,
			record_amss_awake_time_ms / 1000 - record_time_modem_firsttime_awake_s);
		_printk(KERN_INFO "[PM_V] app total sleep: %d s,app total awake: %d s,lcd on total: %d s\n",
			record_time_app_total_sleep_s, record_time_app_total_awake_s,
			record_time_lcdon_total_s);
		if (kernel_sleep_count < 10001) {
			kernel_sleep_count++;
			if (!(kernel_sleep_count % 5))
				_printk(KERN_INFO "[PM_V] kernel_sleep_count=%d\n", kernel_sleep_count);
		} else {
			kernel_sleep_count = 1;
			_printk(KERN_INFO "[PM_V] init again, kernel_sleep_count=%d\n", kernel_sleep_count);
		}
		_printk(KERN_INFO "[PM_V] APP sleep for %3d.%03d s, modem wake %6d ms,(%s),%3d %%o\n",
			(u32)seconds, duration % 1000, modem_wake, method, percent);
		_printk(KERN_INFO "[PM_V] modem_sleep for %3d ---%d%d\n",
			sleep_delta, previous_state, state);
		_printk(KERN_INFO "[PM_V] PhysLinkTotalTime %4d min %4d, DetaPhyslink %4d min %4d in this time\n",
			physical / 60, physical % 60, (physical - previous_physical) / 60,
			(physical - previous_physical) % 60);
	}
	time_updated_when_sleep_awake = now;
	record_amss_current_sleep_or_awake_previous = state;
}
