// SPDX-License-Identifier: GPL-2.0-only
/* Offline layout probe, compiled with the same source and flags as the driver. */
#include "qti_pmic_glink.c"
#define OFF(t, f) const unsigned long off_##t##_##f = offsetof(struct t, f)
#define SIZE(t) const unsigned long size_##t = sizeof(struct t)
OFF(device, parent);
OFF(pmic_glink_dev, dev);
OFF(pmic_glink_dev, dev_list);
OFF(pmic_glink_dev, rpdev_sem);
OFF(pmic_glink_dev, state);
OFF(pmic_glink_dev, client_lock);
OFF(pmic_glink_dev, client_idr);
OFF(pmic_glink_dev, client_dev_list);
OFF(pmic_glink_dev, rpdev);
OFF(pmic_glink_dev, log_enable);
OFF(pmic_glink_dev, log_filter);
OFF(pmic_glink_dev, crash_on_err);
OFF(rpmsg_device, ept);
OFF(pmic_glink_client_data, name);
OFF(pmic_glink_client_data, id);
OFF(pmic_glink_client_data, priv);
OFF(pmic_glink_client_data, msg_cb);
OFF(pmic_glink_client_data, state_cb);
OFF(pmic_glink_client, pgdev);
OFF(pmic_glink_client, name);
OFF(pmic_glink_client, id);
OFF(pmic_glink_client, lock);
OFF(pmic_glink_client, priv);
OFF(pmic_glink_client, msg_cb);
OFF(pmic_glink_client, node);
OFF(pmic_glink_client, state_cb);
SIZE(pmic_glink_dev);
SIZE(pmic_glink_client_data);
SIZE(pmic_glink_client);
