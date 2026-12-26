// SPDX-License-Identifier: GPL-2.0-only
#include <linux/errno.h>
#include <linux/init.h>
#include <linux/module.h>
#include <linux/string.h>
#include "zlog_common.h"

/* Synchronous, private client. No notification or shared log reads. */
static int __init coding_br_zlog_smoke_init(void)
{
	static const char message[] = "coding-br-test";
	struct zlog_mod_info info = {
		.module_no = 0x7ffffffe,
		.client_name = "coding-br-smoke",
		.device_name = "test",
		.ic_name = "test",
		.module_name = "coding-br",
	};
	struct zlog_client *client, *duplicate;
	int ret = -EINVAL;
	int written;

	client = zlog_register_client(&info);
	if (!client) {
		pr_err("Coding-BR zlog smoke: registration failed\n");
		return -ENOMEM;
	}
	duplicate = zlog_register_client(&info);
	if (duplicate != client)
		goto out;
	written = zlog_client_record(client, "%s", message);
	if (written != sizeof(message) - 1 || !client->record_buffer ||
	    client->record_length != sizeof(message) - 1 ||
	    memcmp(client->record_buffer, message, sizeof(message) - 1))
		goto out;
	zlog_reset_client(client);
	if (client->record_length || !client->record_buffer ||
	    client->record_buffer[0] != '\0')
		goto out;
	ret = 0;
out:
	zlog_unregister_client(client);
	if (ret)
		pr_err("Coding-BR zlog smoke: FAIL\n");
	else
		pr_info("Coding-BR zlog smoke: PASS register/record/reset/unregister\n");
	return ret;
}

static void __exit coding_br_zlog_smoke_exit(void)
{
}

module_init(coding_br_zlog_smoke_init);
module_exit(coding_br_zlog_smoke_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Coding-BR synchronous zlog client smoke test");
MODULE_AUTHOR("Coding-BR");
