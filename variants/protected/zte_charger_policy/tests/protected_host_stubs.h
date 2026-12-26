/* SPDX-License-Identifier: GPL-2.0-only */
#include "../../../../drivers/zte_charger_policy/tests/host_stubs.h"
#define MODULE_VERSION(value)
struct module { int unused; };
static struct module host_module;
#define THIS_MODULE (&host_module)
#define READ_ONCE(x) __atomic_load_n(&(x), __ATOMIC_ACQUIRE)
#define WRITE_ONCE(x, v) __atomic_store_n(&(x), (v), __ATOMIC_RELEASE)
#define smp_load_acquire(p) __atomic_load_n((p), __ATOMIC_ACQUIRE)
#define smp_store_release(p, v) __atomic_store_n((p), (v), __ATOMIC_RELEASE)
#define WARN_ON(x) ((x) ? (host_bug(), 1) : 0)
struct power_supply *power_supply_register(struct device *, const struct power_supply_desc *,
                                            const struct power_supply_config *);
void power_supply_unregister(struct power_supply *);
int alarm_cancel(struct alarm *);
bool cancel_delayed_work_sync(struct delayed_work *);
void destroy_workqueue(struct workqueue_struct *);
