/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef NX809J_ZTE_MISC_H
#define NX809J_ZTE_MISC_H

/*
 * Reconstructed interface. See the SM8550 and ZW20 header references in
 * docs/zte-misc-crc-plan.md. The driver only stores the free callback.
 */
struct zte_misc_ops {
	char *node_name;
	int (*set)(const char *value, const void *arg);
	int (*get)(char *buffer, const void *arg);
	void (*free)(void *arg);
	void *arg;
};

int zte_misc_register_callback(struct zte_misc_ops *node_ops, void *arg);
int zte_misc_get_node_val(const char *node_name);
int zte_poweroff_charging_status(void);

#endif
