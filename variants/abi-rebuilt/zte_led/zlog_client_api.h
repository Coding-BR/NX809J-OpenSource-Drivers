/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef NX809J_ZLOG_CLIENT_API_H
#define NX809J_ZLOG_CLIENT_API_H

/* Public declarations shared with the reconstructed zlog_common provider. */
struct zlog_client;
struct zlog_client_ops;
struct zlog_mod_info {
	int module_no;
	const char *name;
	const char *device_name;
	const char *ic_name;
	const char *module_name;
	struct zlog_client_ops *fops;
};

static_assert(sizeof(struct zlog_mod_info) == 0x30);
static_assert(offsetof(struct zlog_mod_info, fops) == 0x28);

void zlog_client_notify(struct zlog_client *client, int error_no);
int zlog_client_record(struct zlog_client *client, const char *fmt, ...);
struct zlog_client *zlog_register_client(struct zlog_mod_info *mod_info);
void zlog_unregister_client(struct zlog_client *client);

#endif
