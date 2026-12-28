// SPDX-License-Identifier: GPL-2.0-only
/*
 * NX809J hardware version driver, reconstructed from the local ARM64 module.
 * Table contents and GPIO sequencing were recovered from the stock ELF.
 */
#define pr_fmt(fmt) "[nubia_hw_version]" fmt

#include <linux/module.h>
#include <linux/platform_device.h>
#include <linux/of_gpio.h>
#include <linux/gpio/consumer.h>
#include <linux/pinctrl/consumer.h>
#include <linux/delay.h>
#include <linux/kobject.h>
#include <linux/sysfs.h>
#include <linux/slab.h>

struct hw_pcb_gpio_map_str {
	u32 gpio1, gpio2, id;
	char name[12];
};
struct hw_rf_band_gpio_map_str {
	u32 gpio1, gpio2;
	char name[12];
};
struct nubia_gpio_pins {
	struct pinctrl *pinctrl;
	struct pinctrl_state *up, *down;
};

u8 nubia_pcb_gpio1_v, nubia_pcb_gpio2_v, nubia_pcb_gpio3_v;
u8 nubia_rf_gpio1_v, nubia_rf_gpio2_v;
int pcb_gpio3;
static int debug_value;
static struct kobject *hw_version_kobj;

static const struct hw_pcb_gpio_map_str hw_pcb_gpio_map[] = {
	{0, 0, 0, "MB_A"}, {0, 2, 1, "MB_B"}, {2, 0, 2, "MB_C"},
	{2, 2, 3, "MB_D"}, {2, 1, 4, "MB_E"}, {1, 2, 5, "MB_E1"},
	{1, 0, 6, "MB_F"}, {0, 1, 7, "MB_F1"}, {1, 1, 8, "MB_G"},
	{3, 3, 9, "UNKNOW"},
};
static const struct hw_pcb_gpio_map_str * const pcb_map[3][3] = {
	{ &hw_pcb_gpio_map[0], &hw_pcb_gpio_map[7], &hw_pcb_gpio_map[1] },
	{ &hw_pcb_gpio_map[6], &hw_pcb_gpio_map[8], &hw_pcb_gpio_map[5] },
	{ &hw_pcb_gpio_map[2], &hw_pcb_gpio_map[4], &hw_pcb_gpio_map[3] },
};
static const struct hw_rf_band_gpio_map_str hw_rf_band_gpio_map[] = {
	{0, 0, "COMMON"}, {0, 2, "CHINA"}, {2, 0, "JAPAN"},
	{2, 2, "SAUDI"}, {0, 1, "***"}, {2, 1, "***"}, {1, 0, "***"},
};
static const unsigned long rf_map0[] = { 0, 4, 1 };
static const unsigned long rf_map2[] = { 2, 5, 3 };
static const char charge_names[3][4] = { "V2A", "V1A", "V1B" };
static const int hml_values[] = { 0, 2, 1 };

static const struct hw_pcb_gpio_map_str *nubia_pcb_entry(void)
{
	if (nubia_pcb_gpio1_v < 3 && nubia_pcb_gpio2_v < 3)
		return pcb_map[nubia_pcb_gpio1_v][nubia_pcb_gpio2_v];
	if (nubia_pcb_gpio1_v == 3 && nubia_pcb_gpio2_v == 3)
		return &hw_pcb_gpio_map[9];
	return NULL;
}

const struct hw_pcb_gpio_map_str *nubia_get_pcb_table_item_by_gpio(
		const struct hw_pcb_gpio_map_str *map, unsigned int count)
{
	if (!map)
		return NULL;
	while (count--) {
		if (map->gpio1 == nubia_pcb_gpio1_v &&
		    map->gpio2 == nubia_pcb_gpio2_v)
			return map;
		map++;
	}
	return NULL;
}

int nubia_get_hw_id(void)
{
	const struct hw_pcb_gpio_map_str *entry = nubia_pcb_entry();
	int id = entry ? entry->id : 9;

	if (debug_value == 1 && entry)
		pr_info("pcb_type=%x\n", id);
	return id;
}
EXPORT_SYMBOL_GPL(nubia_get_hw_id);

void nubia_get_hw_pcb_version(char *result)
{
	const struct hw_pcb_gpio_map_str *entry = nubia_pcb_entry();
	const char *name;
	size_t len;

	if (!result)
		return;
	if (!entry) {
		memcpy(result, "unknow", 7);
		return;
	}
	name = entry->name;
	len = strnlen(name, sizeof(entry->name));
	if (len >= sizeof(entry->name))
		__fortify_panic(FORTIFY_READ, sizeof(entry->name), len + 1);
	memcpy(result, name, len + 1);
}
EXPORT_SYMBOL_GPL(nubia_get_hw_pcb_version);

int charger_100W(void) { return nubia_pcb_gpio3_v == 0; }
EXPORT_SYMBOL(charger_100W);
int charger_80W(void) { return nubia_pcb_gpio3_v == 2; }
EXPORT_SYMBOL(charger_80W);

const char *nubia_get_rf_band_by_gpio(const struct hw_rf_band_gpio_map_str *map,
				     unsigned int count)
{
	if (map) {
		while (count--) {
			if (map->gpio1 == nubia_rf_gpio1_v &&
			    map->gpio2 == nubia_rf_gpio2_v)
				return map->name;
			map++;
		}
	}
	return "unknow";
}
EXPORT_SYMBOL_GPL(nubia_get_rf_band_by_gpio);

int nubia_gpio_ctrl1(struct platform_device *pdev)
{
	struct nubia_gpio_pins *pins = platform_get_drvdata(pdev);

	if (!pins) {
		dev_err(&pdev->dev, "Cannot get hw gpio info\n");
		return -EINVAL;
	}
	if (!pins->down) {
		pr_err("nubia hw pinctrl down state is null\n");
		return -EINVAL;
	}
	return pinctrl_select_state(pins->pinctrl, pins->down);
}

int nubia_gpio_ctrl(struct platform_device *pdev)
{
	struct nubia_gpio_pins *pins;
	int ret;

	pins = devm_kzalloc(&pdev->dev, sizeof(*pins), GFP_KERNEL);
	if (!pins)
		return -ENOMEM;
	pins->pinctrl = devm_pinctrl_get(&pdev->dev);
	if (IS_ERR_OR_NULL(pins->pinctrl)) {
		dev_err(&pdev->dev, "Cannot get hw gpio pinctrl\n");
		ret = PTR_ERR(pins->pinctrl);
		goto free;
	}
	pins->up = pinctrl_lookup_state(pins->pinctrl, "pull_up_default");
	if (IS_ERR_OR_NULL(pins->up)) {
		dev_err(&pdev->dev, "Cannot get hw gpio pullup pinctrl state\n");
		ret = PTR_ERR(pins->up);
		goto put;
	}
	pins->down = pinctrl_lookup_state(pins->pinctrl, "pull_down_default");
	if (IS_ERR_OR_NULL(pins->down)) {
		dev_err(&pdev->dev, "Cannot get hw gpio pulldown pinctrl state\n");
		ret = PTR_ERR(pins->down);
		goto put;
	}
	if (pinctrl_select_state(pins->pinctrl, pins->up))
		dev_err(&pdev->dev, "set hw gpio pullup state fail:\n");
	platform_set_drvdata(pdev, pins);
	return 0;
put:
	devm_pinctrl_put(pins->pinctrl);
free:
	devm_kfree(&pdev->dev, pins);
	return ret;
}

static int nubia_get_gpio_status(int gpio)
{
	int value;

	gpiod_direction_input(gpio_to_desc(gpio));
	msleep(1);
	value = gpiod_get_raw_value(gpio_to_desc(gpio));
	if (debug_value == 1)
		pr_info("read_gpio=%x\n", value & 0xff);
	return value;
}

static void request_gpio(int gpio, const char *label)
{
	int ret = gpio_request(gpio, label);

	if (ret < 0)
		pr_err("Failed to request GPIO:%d, ERRNO:%d\n", gpio, ret);
}

static int nubia_hw_ver_probe(struct platform_device *pdev)
{
	struct device_node *np;
	int pcb1, pcb2 = 0, rf1, rf2, n;
	const struct hw_pcb_gpio_map_str *entry;

	if (!pdev)
		return -EPROBE_DEFER;
	np = pdev->dev.of_node;
	pcb1 = of_get_named_gpio(np, "qcom,pcb-gpio1", 0);
	if (pcb1 < 0) {
		dev_err(&pdev->dev, "parse pcb_gpio error!!\n");
		return -EPROBE_DEFER;
	}
	request_gpio(pcb1, "NUBIA_HW_PCB_GPIO1");
	n = of_get_named_gpio(np, "qcom,pcb-gpio2", 0);
	if (n >= 0) {
		pcb2 = n;
		request_gpio(pcb2, "NUBIA_HW_PCB_GPIO2");
		pcb_gpio3 = of_get_named_gpio(np, "qcom,pcb-gpio3", 0);
		if (pcb_gpio3 >= 0)
			request_gpio(pcb_gpio3, "NUBIA_HW_PCB_GPIO3");
	}
	rf1 = of_get_named_gpio(np, "qcom,rf-gpio1", 0);
	rf2 = rf1 < 0 ? -1 : of_get_named_gpio(np, "qcom,rf-gpio2", 0);
	if (rf1 < 0 || rf2 < 0) {
		dev_err(&pdev->dev, "parse rf_gpio error!!\n");
		return -EPROBE_DEFER;
	}
	request_gpio(rf1, "NUBIA_RF_PCB_GPIO1");
	request_gpio(rf2, "NUBIA_HW_RF_GPIO2");
	if (nubia_gpio_ctrl(pdev))
		return -ENODEV;

	nubia_pcb_gpio1_v = nubia_get_gpio_status(pcb1);
	nubia_pcb_gpio2_v = nubia_get_gpio_status(pcb2);
	nubia_pcb_gpio3_v = nubia_get_gpio_status(pcb_gpio3);
	nubia_rf_gpio1_v = nubia_get_gpio_status(rf1);
	nubia_rf_gpio2_v = nubia_get_gpio_status(rf2);
	msleep(20);
	if (nubia_gpio_ctrl1(pdev))
		return -ENODEV;
	nubia_pcb_gpio1_v += nubia_get_gpio_status(pcb1);
	nubia_pcb_gpio2_v += nubia_get_gpio_status(pcb2);
	nubia_pcb_gpio3_v += nubia_get_gpio_status(pcb_gpio3);
	entry = nubia_pcb_entry();
	if (entry)
		printk(KERN_ERR "pcb version: %s", entry->name);
	else
		printk(KERN_ERR "pcb version: unknown");
	nubia_rf_gpio1_v += nubia_get_gpio_status(rf1);
	nubia_rf_gpio2_v += nubia_get_gpio_status(rf2);
	return 0;
}

static void nubia_hw_ver_remove(struct platform_device *pdev)
{
	struct nubia_gpio_pins *pins = platform_get_drvdata(pdev);

	if (pins && pins->pinctrl)
		devm_pinctrl_put(pins->pinctrl);
	devm_kfree(&pdev->dev, pins);
}

static ssize_t debug_value_show(struct kobject *k, struct kobj_attribute *a, char *buf)
{
	return snprintf(buf, 5, "%d", debug_value);
}
static ssize_t debug_value_store(struct kobject *k, struct kobj_attribute *a,
				 const char *buf, size_t count)
{
	sscanf(buf, "%d", &debug_value);
	return count;
}
static ssize_t nubia_hw_pcb_version_show(struct kobject *k, struct kobj_attribute *a, char *buf)
{
	if (!buf)
		return 0;
	nubia_get_hw_pcb_version(buf);
	if (debug_value == 1)
		pr_info("pcb_ver=%s\n", buf);
	return snprintf(buf, 12, "%s", buf);
}
static ssize_t nubia_hw_rf_band_show(struct kobject *k, struct kobj_attribute *a, char *buf)
{
	const char *name = "unknow";

	if (!buf)
		return 0;
	if (nubia_rf_gpio1_v == 0 && nubia_rf_gpio2_v < 3)
		name = hw_rf_band_gpio_map[rf_map0[nubia_rf_gpio2_v]].name;
	else if (nubia_rf_gpio1_v == 1 && nubia_rf_gpio2_v == 0)
		name = hw_rf_band_gpio_map[6].name;
	else if (nubia_rf_gpio1_v == 2 && nubia_rf_gpio2_v < 3)
		name = hw_rf_band_gpio_map[rf_map2[nubia_rf_gpio2_v]].name;
	if (debug_value == 1)
		pr_info("hw_rf_band=%s\n", name);
	return snprintf(buf, 12, "%s", name);
}
static ssize_t nubia_charge_version_show(struct kobject *k, struct kobj_attribute *a, char *buf)
{
	if (!buf)
		return 0;
	if (nubia_pcb_gpio3_v < 3)
		memcpy(buf, charge_names[nubia_pcb_gpio3_v], 4);
	if (debug_value == 1)
		pr_info("nubia_charge_version=%s\n", buf);
	return snprintf(buf, 12, "%s", buf);
}
static ssize_t hml_config_version_show(struct kobject *k, struct kobj_attribute *a, char *buf)
{
	int value;

	if (!buf)
		return 0;
	value = nubia_pcb_gpio3_v < 3 ? hml_values[nubia_pcb_gpio3_v] : -1;
	if (debug_value == 1)
		pr_info("hml_config_version=%d\n", value);
	return snprintf(buf, 5, "%d", value);
}

static struct kobj_attribute debug_value_attr = __ATTR(debug_value, 0664, debug_value_show, debug_value_store);
static struct kobj_attribute pcb_version_attr = __ATTR(pcb_version, 0664, nubia_hw_pcb_version_show, NULL);
static struct kobj_attribute hw_rf_band_attr = __ATTR(rf_version, 0664, nubia_hw_rf_band_show, NULL);
static struct kobj_attribute charge_version_attr = __ATTR(charge_version, 0664, nubia_charge_version_show, NULL);
static struct kobj_attribute hml_config_attr = __ATTR(hml_version, 0664, hml_config_version_show, NULL);
static struct attribute *nubia_hw_version_attrs[] = {
	&debug_value_attr.attr, &pcb_version_attr.attr, &hw_rf_band_attr.attr,
	&charge_version_attr.attr, &hml_config_attr.attr, NULL,
};
static const struct attribute_group nubia_hw_version_attr_group = {
	.attrs = nubia_hw_version_attrs,
};
static const struct of_device_id of_match[] = {
	{ .compatible = "nubia_hw_gpio_ctrl" }, {}
};
static struct platform_driver hardware_ver_driver = {
	.probe = nubia_hw_ver_probe,
	.remove = nubia_hw_ver_remove,
	.driver = { .name = "nubia_hw_ver_gpio", .of_match_table = of_match },
};
int __init nubia_hw_version_init(void)
{
	int ret;

	if (debug_value == 1)
		pr_info("nubia_hw_version creat attributes start \n");
	__platform_driver_register(&hardware_ver_driver, THIS_MODULE);
	hw_version_kobj = kobject_create_and_add("nubia_hw_version", NULL);
	if (!hw_version_kobj) {
		printk(KERN_ERR "%s: nubia_hw_version kobj create error\n", __func__);
		return -ENOMEM;
	}
	ret = sysfs_create_group(hw_version_kobj, &nubia_hw_version_attr_group);
	if (ret)
		printk(KERN_ERR "%s: failed to create nubia_hw_version group attributes\n", __func__);
	if (debug_value == 1)
		pr_info("nubia_hw_version creat attributes end \n");
	return ret;
}
static void __exit nubia_hw_version_exit(void)
{
	sysfs_remove_group(hw_version_kobj, &nubia_hw_version_attr_group);
	kobject_put(hw_version_kobj);
}
module_init(nubia_hw_version_init);
module_exit(nubia_hw_version_exit);
MODULE_LICENSE("GPL v2");
MODULE_DESCRIPTION("nubia_hw_version driver");
MODULE_ALIAS("platform:nubia_hw_version");
