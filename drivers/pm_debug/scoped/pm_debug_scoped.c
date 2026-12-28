// SPDX-License-Identifier: GPL-2.0-only
/*
 * Scoped reconstruction from NX809J pm_debug.ko.
 * This object contains selected helpers only. It is not a loadable driver.
 */
#include <linux/build_bug.h>
#include <linux/netfilter.h>
#include <linux/rcupdate.h>
#include <linux/skbuff.h>
#include <net/sock.h>

static_assert(offsetof(struct nf_hook_state, sk) == 0x18);
static_assert(offsetof(struct sk_buff, len) == 0x70);
static_assert(offsetof(struct sk_buff, data_len) == 0x74);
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

u32 get_uid_from_state(const struct nf_hook_state *state)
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
#include <linux/printk.h>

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

/* Lifecycle helpers depend on the still-unreconstructed statistics recorder. */
int mEnableRrecordFlag_ZTE;
u32 *zte_imem_ptr;
extern void record_sleep_awake_time_vendor(int resume);

int zte_pm_debug_probe(void)
{
	record_sleep_awake_time_vendor(1);
	if (zte_imem_ptr) {
		WRITE_ONCE(*zte_imem_ptr, 0);
		_printk(KERN_INFO "PM notify app resume\n");
	}
	_printk(KERN_INFO "PM notify app resume when %s \n", __func__);
	return 0;
}

void zte_pm_debug_remove(void)
{
	_printk(KERN_INFO "PM notify remove %s \n", __func__);
}

int zte_pm_debug_suspend(void)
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

int zte_pm_debug_resume(void)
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

/* The packet filters themselves remain to be reconstructed. */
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

extern void pm_subsystems_resume_suspend(unsigned long resume);

void clk_debug_suspend_trace_probe(void *data, const char *action, int value,
				   unsigned int start)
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

int tcp_output_debug;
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
