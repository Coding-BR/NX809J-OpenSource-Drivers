// SPDX-License-Identifier: GPL-2.0-only
/*
 * Offline reconstruction of the NX809J fan driver.
 * The stock driver calls the PWM provider's apply callback directly.
 * Its resource lifetime and hardware behavior require further review.
 */
#include <linux/atomic.h>
#include <linux/hrtimer.h>
#include <linux/gpio.h>
#include <linux/gpio/consumer.h>
#include <linux/interrupt.h>
#include <linux/kernel.h>
#include <linux/module.h>
#include <linux/mutex.h>
#include <linux/of.h>
#include <linux/of_gpio.h>
#include <linux/platform_device.h>
#include <linux/pinctrl/consumer.h>
#include <linux/pwm.h>
#include <linux/regulator/consumer.h>
#include <linux/delay.h>
#include <linux/slab.h>
#include <linux/sysfs.h>

struct fan_data {
	u8 level, saved_level, phase, reserved0;
	atomic_t pulses;
	u32 rpm;
	bool enabled;
	u8 reserved1[3];
	int pwm_gpio, speed_gpio, reserved_gpio, irq;
	u64 reserved2;
	struct hrtimer timer;
	struct pwm_device *pwm;
	u8 reserved3[56];
};

struct fan_chip {
	struct device *dev;
	struct fan_data *fan;
	struct kobject *kobj;
	struct mutex lock;
	struct regulator *supply;
	u64 reserved;
};

static_assert(offsetof(struct fan_data, timer) == 0x28);
static_assert(offsetof(struct fan_data, pwm) == 0x68);
static_assert(sizeof(struct fan_data) == 0xa8);
static_assert(offsetof(struct fan_chip, supply) == 0x48);
static_assert(sizeof(struct fan_chip) == 0x58);

static struct fan_chip *chip;
static int rpm_reset_count;

/* Match the provider call made by the stock module. */
static int fan_apply(struct pwm_device *pwm, const struct pwm_state *state)
{
	return pwm->chip->ops->apply(pwm->chip, pwm, state);
}

static int fan_level_set(struct fan_data *fan, u8 level)
{
	struct pwm_state state = {};
	int gpio_value, ret;

	if (fan->level == level)
		return 0;
	if (chip->supply) {
		int enabled = regulator_is_enabled(chip->supply);

		if (!level && enabled)
			regulator_disable(chip->supply);
		else if (level && !enabled) {
			int power_ret = regulator_enable(chip->supply);

			if (power_ret)
				pr_err("soc_fan: regulator enable failed: %d\n", power_ret);
			msleep(10);
		}
	}
	state.period = 40000;
	state.duty_cycle = (u32)level * 8000;
	state.polarity = fan->pwm->state.polarity;
	state.usage_power = fan->pwm->state.usage_power;
	state.enabled = !!level;
	gpio_value = gpiod_get_raw_value(gpio_to_desc(chip->fan->pwm_gpio));
	if (level == 5) {
		if (gpio_value == 1)
			gpiod_direction_output_raw(gpio_to_desc(chip->fan->pwm_gpio), 0);
		state.period = fan->pwm->args.period;
		state.duty_cycle = 0;
		state.polarity = fan->pwm->args.polarity;
		state.enabled = false;
	} else if (gpio_value == 0) {
		gpiod_direction_output_raw(gpio_to_desc(chip->fan->pwm_gpio), 1);
	}
	ret = fan_apply(fan->pwm, &state);
	if (ret >= 0)
		fan->level = level;
	return ret;
}

static enum hrtimer_restart fan_hrtimer_hander(struct hrtimer *timer)
{
	struct fan_data *fan = chip->fan;

	if (fan->phase == 2) {
		fan->phase = 3;
		fan->rpm = atomic_read(&fan->pulses);
		disable_irq_nosync(fan->irq);
		return HRTIMER_NORESTART;
	}
	if (fan->phase == 1) {
		atomic_set(&fan->pulses, 0);
		fan->phase = 2;
		hrtimer_start_range_ns(&fan->timer, 500000000, 0, HRTIMER_MODE_REL);
		enable_irq(fan->irq);
		return HRTIMER_RESTART;
	}
	return HRTIMER_NORESTART;
}

static irqreturn_t fan_speed_irq_proc(int irq, void *data)
{
	struct fan_chip *fc = data;

	atomic_inc(&fc->fan->pulses);
	return IRQ_HANDLED;
}

static int nb_fan_parse_dt(struct fan_chip *fc)
{
	struct device_node *parent = fc->dev->of_node, *child = NULL;
	struct pwm_state state = {};
	const char *label;
	int count = 0, ret;

	while ((child = of_get_next_available_child(parent, child)))
		count++;
	if (!count)
		return -ENODEV;
	if (count != 1)
		return -EINVAL;
	fc->fan = devm_kzalloc(fc->dev, sizeof(*fc->fan), GFP_KERNEL);
	if (!fc->fan)
		return -ENOMEM;
	child = of_get_next_available_child(parent, NULL);
	if (!child)
		return 0;
	label = of_get_property(child, "label", NULL);
	if (!label)
		label = child->name;
	if (!label)
		return -ENODEV;
	if (!strncmp(label, "fan", 3)) {
		fc->fan->pwm = devm_fwnode_pwm_get(fc->dev, of_fwnode_handle(child), NULL);
		if (IS_ERR(fc->fan->pwm))
			return PTR_ERR(fc->fan->pwm);
		state.period = fc->fan->pwm->args.period;
		state.polarity = fc->fan->pwm->args.polarity;
		state.usage_power = fc->fan->pwm->state.usage_power;
		ret = fan_apply(fc->fan->pwm, &state);
		if (ret)
			return ret;
	}
	of_get_next_available_child(parent, child);
	return 0;
}

static int nb_fan_gpio_proc(struct fan_chip *fc)
{
	struct fan_data *fan = fc->fan;
	int ret;

	if (!fan)
		return -EACCES;
	fan->speed_gpio = of_get_named_gpio(fc->dev->of_node, "fan,speed-gpio", 0);
	if (fan->speed_gpio < 0)
		return fan->speed_gpio;
	ret = gpio_request(fan->speed_gpio, "fan_speed_gpio");
	if (ret)
		return ret;
	fan->irq = gpiod_to_irq(gpio_to_desc(fan->speed_gpio));
	ret = request_threaded_irq(fan->irq, fan_speed_irq_proc, NULL, 0x200002,
				   "fan_speed_int", fc);
	if (ret < 0)
		return ret;
	disable_irq(fan->irq);
	fan->pwm_gpio = of_get_named_gpio(fc->dev->of_node, "fan,pwm-gpio", 0);
	if (fan->pwm_gpio < 0)
		return fan->pwm_gpio;
	gpiod_get_raw_value(gpio_to_desc(fan->pwm_gpio));
	return 0;
}

static ssize_t fan_enable_show(struct kobject *kobj, struct kobj_attribute *attr, char *buf)
{
	return sprintf(buf, "%d\n", chip->fan->enabled);
}

static ssize_t fan_level_show(struct kobject *kobj, struct kobj_attribute *attr, char *buf)
{
	struct fan_data *fan = chip->fan;

	return sprintf(buf, "%d\n", fan->enabled ? fan->level : fan->saved_level);
}

static ssize_t fan_enable_store(struct kobject *kobj, struct kobj_attribute *attr,
				const char *buf, size_t count)
{
	struct fan_data *fan = chip->fan;
	int value = 0;

	sscanf(buf, "%d", &value);
	if (fan->enabled == !!value)
		return count;
	fan->enabled = !!value;
	mutex_lock(&chip->lock);
	if (!fan->enabled) {
		fan->saved_level = fan->level;
		fan_level_set(fan, 0);
	} else if (fan->saved_level) {
		fan_level_set(fan, fan->saved_level);
		fan->saved_level = 0;
	}
	mutex_unlock(&chip->lock);
	return count;
}

static ssize_t fan_level_store(struct kobject *kobj, struct kobj_attribute *attr,
			       const char *buf, size_t count)
{
	struct fan_data *fan = chip->fan;
	unsigned int value = 0;
	int ret = 0;

	sscanf(buf, "%d", &value);
	if (value > 5)
		return -EINVAL;
	if (!fan->enabled)
		fan->saved_level = value;
	else {
		mutex_lock(&chip->lock);
		ret = fan_level_set(fan, value);
		mutex_unlock(&chip->lock);
	}
	return ret ? ret : count;
}

static ssize_t fan_pwm_store(struct kobject *kobj, struct kobj_attribute *attr,
			     const char *buf, size_t count)
{
	struct pwm_state state = {};
	struct pwm_device *pwm = chip->fan->pwm;
	unsigned int value = 0;
	int ret;

	sscanf(buf, "%d", &value);
	if (value > 100)
		return -EINVAL;
	mutex_lock(&chip->lock);
	state.period = 40000;
	state.duty_cycle = value * 400;
	state.polarity = pwm->state.polarity;
	state.usage_power = pwm->state.usage_power;
	state.enabled = true;
	ret = fan_apply(pwm, &state);
	mutex_unlock(&chip->lock);
	return ret ? ret : count;
}

static ssize_t fan_speed_show(struct kobject *kobj, struct kobj_attribute *attr, char *buf)
{
	struct fan_data *fan = chip->fan;
	u32 measured, estimate = 0;
	u8 level;

	mutex_lock(&chip->lock);
	if (!fan->level)
		goto out;
	fan->phase = 1;
	hrtimer_start_range_ns(&fan->timer, 1000000, 0, HRTIMER_MODE_REL);
	msleep(1000);
	level = fan->level;
	measured = fan->rpm * 40;
	if (measured > 4000) {
		if (level == 3)
			estimate = fan->rpm + 13000;
		else if (level == 4)
			estimate = fan->rpm + 16000;
		else if (level == 5)
			estimate = fan->rpm + 19000;
	}
	estimate = max(estimate, measured);
	if (level && estimate <= (u32)level * 1000) {
		if (rpm_reset_count > 10)
			goto out;
		fan_level_set(fan, 0);
		if (chip->supply && regulator_is_enabled(chip->supply))
			regulator_disable(chip->supply);
		msleep(50);
		if (chip->supply && !regulator_is_enabled(chip->supply)) {
			int power_ret = regulator_enable(chip->supply);

			if (power_ret)
				pr_err("soc_fan: regulator enable failed: %d\n", power_ret);
			msleep(10);
		}
		fan_level_set(fan, level);
		rpm_reset_count++;
	} else {
		rpm_reset_count = 0;
	}
out:
	mutex_unlock(&chip->lock);
	return sprintf(buf, "%d\n", estimate);
}

static struct kobj_attribute fan_enable_attr = __ATTR(fan_enable, 0664, fan_enable_show, fan_enable_store);
static struct kobj_attribute fan_speed_level_attr = __ATTR(fan_speed_level, 0664, fan_level_show, fan_level_store);
static struct kobj_attribute fan_speed_pwm_attr = __ATTR(fan_speed_pwm, 0664, NULL, fan_pwm_store);
static struct kobj_attribute fan_speed_count_attr = __ATTR(fan_speed_count, 0664, fan_speed_show, NULL);
static struct attribute *chip_attrs[] = {
	&fan_enable_attr.attr, &fan_speed_level_attr.attr, &fan_speed_pwm_attr.attr,
	&fan_speed_count_attr.attr, NULL,
};
static const struct attribute_group chip_attr_group = { .attrs = chip_attrs };

static int nb_fan_probe(struct platform_device *pdev)
{
	struct pinctrl *pinctrl;
	struct pinctrl_state *state;
	u32 voltage;
	int ret;

	chip = devm_kzalloc(&pdev->dev, sizeof(*chip), GFP_KERNEL);
	if (!chip)
		return -ENOMEM;
	chip->dev = &pdev->dev;
	chip->supply = regulator_get(chip->dev, "fan,avdd");
	if (IS_ERR(chip->supply))
		return PTR_ERR(chip->supply);
	if (of_property_read_u32(chip->dev->of_node, "fan,voltage", &voltage))
		voltage = 2800000;
	ret = regulator_set_voltage(chip->supply, voltage, voltage);
	if (ret)
		return ret;
	ret = regulator_is_enabled(chip->supply);
	if (ret)
		return ret;
	pinctrl = devm_pinctrl_get(chip->dev);
	if (IS_ERR_OR_NULL(pinctrl))
		return PTR_ERR_OR_ZERO(pinctrl);
	state = pinctrl_lookup_state(pinctrl, "default");
	if (IS_ERR_OR_NULL(state))
		return PTR_ERR_OR_ZERO(state);
	ret = pinctrl_select_state(pinctrl, state);
	if (ret)
		return ret;
	ret = nb_fan_parse_dt(chip);
	if (ret < 0)
		return ret;
	ret = nb_fan_gpio_proc(chip);
	if (ret)
		return ret;
	mutex_init(&chip->lock);
	hrtimer_init(&chip->fan->timer, CLOCK_MONOTONIC, HRTIMER_MODE_REL);
	chip->fan->timer.function = fan_hrtimer_hander;
	platform_set_drvdata(pdev, chip);
	chip->kobj = kobject_create_and_add("fan", kernel_kobj);
	if (!chip->kobj)
		return -ENOMEM;
	return sysfs_create_group(chip->kobj, &chip_attr_group);
}

static void nb_fan_remove(struct platform_device *pdev)
{
	struct fan_chip *fc = platform_get_drvdata(pdev);

	sysfs_remove_group(fc->kobj, &chip_attr_group);
	platform_set_drvdata(pdev, NULL);
}

static const struct of_device_id nubia_fan_of_match[] = {
	{ .compatible = "soc,fan" }, {}
};
MODULE_DEVICE_TABLE(of, nubia_fan_of_match);
static struct platform_driver nubia_fan_driver = {
	.probe = nb_fan_probe,
	.remove = nb_fan_remove,
	.driver = { .name = "soc,fan", .of_match_table = nubia_fan_of_match },
};
module_platform_driver(nubia_fan_driver);
MODULE_INFO(built_with, "DDK");
MODULE_SOFTDEP("pre: leds-qcom-lpg");
MODULE_LICENSE("GPL v2");
MODULE_DESCRIPTION("NUBIA FAN driver");
