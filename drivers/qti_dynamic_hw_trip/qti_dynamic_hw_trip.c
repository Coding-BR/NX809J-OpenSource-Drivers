// SPDX-License-Identifier: GPL-2.0-only
/* Offline reconstruction research. Vendor SCMI callback types remain under review. */
#include <linux/module.h>
#include <linux/platform_device.h>
#include <linux/of.h>
#include <linux/scmi_protocol.h>
#include <linux/thermal.h>
#include <linux/sched/clock.h>
#include <linux/sched.h>
#include <linux/slab.h>
#include <linux/ipc_logging.h>

extern struct scmi_device *platform_get_qcom_scmi_device(int id);

struct dynamic_vendor_ops {
	int (*set)(const struct scmi_protocol_handle *, void *, u64, u32, u64);
	int (*get)(const struct scmi_protocol_handle *, void *, u64, u32, u64, u64);
};

struct dynamic_trip_data {
	char name[0x18];
	struct scmi_device *sdev;
	struct device *dev;
	const struct dynamic_vendor_ops *ops;
	struct scmi_protocol_handle *ph;
	struct thermal_zone_device *zone;
	u32 cluster;
	u32 reserved;
	void *log;
	int last_temp;
	u32 padding;
	u64 last_time;
};

#define DYNTJ_MESSAGE 0x6a746e7964ULL

static int qcom_dynamic_hw_get_cur_trip(struct thermal_zone_device *zone, int *temp)
{
	struct dynamic_trip_data *data = thermal_zone_device_priv(zone);
	u32 value;
	int ret = -1;

	if (!data->ops)
		return ret;
	value = data->cluster;
	ret = data->ops->get(data->ph, &value, DYNTJ_MESSAGE, 1, 4, 4);
	if (ret < 0)
		dev_err(data->dev, "Error to get dyntj trip for %s ret=%d\n", (char *)data, ret);
	else
		*temp = value;
	return ret;
}

static int qcom_dynamic_hw_set_trip_temp(struct thermal_zone_device *zone,
					const struct thermal_trip *trip, int temp)
{
	struct dynamic_trip_data *data = thermal_zone_device_priv(zone);
	struct { u32 cluster; int temp; } request;
	int ret = -1;

	if (!data->ops)
		return ret;
	request.cluster = data->cluster;
	request.temp = temp;
	ret = data->ops->set(data->ph, &request, DYNTJ_MESSAGE, 1, 8);
	if (ret < 0) {
		dev_err(data->dev, "Error to set dyntj for trip:%d for %s ret=%d\n",
			temp, (char *)data, ret);
		return ret;
	}
	if (data && data->log)
		ipc_log_string(data->log, "[%s] Dynamic threshold request for %s: %d\n",
			       current->comm, (char *)data, temp);
	data->last_temp = temp;
	data->last_time = sched_clock();
	return 0;
}

static const struct thermal_zone_device_ops tzone_ops = {
	.get_temp = qcom_dynamic_hw_get_cur_trip,
	.set_trip_temp = qcom_dynamic_hw_set_trip_temp,
};

static struct thermal_zone_params tzone_params = {
	.governor_name = "user_space",
	.no_hwmon = true,
};

static int qcom_dynamic_hw_thermal_trip_probe(struct platform_device *pdev)
{
	u32 value;
	u32 cluster;
	struct thermal_trip trip = {
		.type = THERMAL_TRIP_PASSIVE,
		.flags = THERMAL_TRIP_FLAG_RW_TEMP,
	};
	struct device *dev = &pdev->dev;
	struct dynamic_trip_data *data;
	int ret;

	ret = of_property_read_variable_u32_array(dev->of_node, "qcom,cpu-cluster-type",
						   &cluster, 1, 0);
	if (ret < 0)
		return -ENODEV;
	data = devm_kzalloc(dev, sizeof(*data), GFP_KERNEL);
	if (!data)
		return -ENOMEM;
	data->dev = dev;
	data->sdev = platform_get_qcom_scmi_device(0);
	if (IS_ERR(data->sdev)) {
		ret = PTR_ERR(data->sdev);
		if (ret != -EPROBE_DEFER)
			dev_err(dev, "Error getting scmi_dev for cpu_cluster_%d ret=%d\n", cluster, ret);
		return ret;
	}
	data->ops = data->sdev->handle->devm_protocol_get(data->sdev, 0x80, &data->ph);
	if (IS_ERR(data->ops)) {
		ret = PTR_ERR(data->ops);
		data->ops = NULL;
		dev_err(dev, "Error getting vendor protocol ops: %d\n", ret);
		return ret;
	}
	snprintf(data->name, 0x14, "cpu-hw-trip-%d", cluster);
	data->cluster = cluster;
	data->log = ipc_log_context_create(2, data->name, 0);
	if (!data->log)
		dev_err(dev, "%s: unable to create IPC Logging for %s\n", __func__, data->name);
	if (data->ops) {
		value = cluster;
		ret = data->ops->get(data->ph, &value, DYNTJ_MESSAGE, 1, 4, 4);
		if (ret < 0)
			dev_err(dev, "Error to get dyntj trip for %s ret=%d\n", (char *)data, ret);
		else
			trip.temperature = value;
	}
	data->zone = thermal_zone_device_register_with_trips((char *)data, &trip, 1, data,
							    &tzone_ops, &tzone_params, 0, 0);
	if (IS_ERR(data->zone)) {
		ret = PTR_ERR(data->zone);
		data->zone = NULL;
		return ret;
	}
	platform_set_drvdata(pdev, data);
	return 0;
}

static void qcom_dynamic_hw_thermal_trip_remove(struct platform_device *pdev)
{
	struct dynamic_trip_data *data = platform_get_drvdata(pdev);

	if (data->zone)
		thermal_zone_device_unregister(data->zone);
	if (data->log)
		ipc_log_context_destroy(data->log);
}

static const struct of_device_id qcom_dynamic_hw_thermal_trip_table[] = {
	{ .compatible = "qcom,thermal-hw-trip" },
	{ }
};
MODULE_DEVICE_TABLE(of, qcom_dynamic_hw_thermal_trip_table);

static struct platform_driver qcom_dynamic_hw_thermal_trip_driver = {
	.probe = qcom_dynamic_hw_thermal_trip_probe,
	.remove = qcom_dynamic_hw_thermal_trip_remove,
	.driver = {
		.name = "qcom,thermal-hw-trip",
		.of_match_table = qcom_dynamic_hw_thermal_trip_table,
		.suppress_bind_attrs = true,
	},
};
module_platform_driver(qcom_dynamic_hw_thermal_trip_driver);
MODULE_LICENSE("GPL");
