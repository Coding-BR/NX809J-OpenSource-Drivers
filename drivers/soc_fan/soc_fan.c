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
	bool supply_enabled;
};

static_assert(offsetof(struct fan_data, timer) == 0x28);
static_assert(offsetof(struct fan_data, pwm) == 0x68);
static_assert(sizeof(struct fan_data) == 0xa8);
static_assert(offsetof(struct fan_chip, supply) == 0x48);
static_assert(sizeof(struct fan_chip) == 0x58);

static struct fan_chip *chip;
static DEFINE_MUTEX(fan_bind_lock);
static int rpm_reset_count;

/* Match the provider call made by the stock module. */
static int fan_apply(struct pwm_device *pwm, const struct pwm_state *state)
{
	return pwm->chip->ops->apply(pwm->chip, pwm, state);
}

/* Track this consumer's reference independently of the shared rail state. */
static int fan_supply_enable(void)
{
	int ret;

	if (!chip->supply || chip->supply_enabled)
		return 0;
	ret = regulator_enable(chip->supply);
	if (!ret) {
		chip->supply_enabled = true;
		msleep(10);
	}
	return ret;
}

static int fan_supply_disable(void)
{
	int ret;

	if (!chip->supply || !chip->supply_enabled)
		return 0;
	ret = regulator_disable(chip->supply);
	if (!ret)
		chip->supply_enabled = false;
	return ret;
}

static int fan_level_set(struct fan_data *fan, u8 level)
{
	struct pwm_state state = {};
	int gpio_value, ret;
	bool acquired = false;

	if (fan->level == level)
		return level ? 0 : fan_supply_disable();
	if (level && chip->supply && !chip->supply_enabled) {
		ret = fan_supply_enable();
		if (ret)
			return ret;
		acquired = true;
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
	if (ret >= 0) {
		fan->level = level;
		if (!level)
			return fan_supply_disable();
	} else if (acquired) {
		fan_supply_disable();
	}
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
		return -ENODEV;
	label = of_get_property(child, "label", NULL);
	if (!label)
		label = child->name;
	if (!label || strncmp(label, "fan", 3)) {
		ret = -ENODEV;
		goto out_put;
	}
	fc->fan->pwm = devm_fwnode_pwm_get(fc->dev, of_fwnode_handle(child), NULL);
	if (IS_ERR(fc->fan->pwm)) {
		ret = PTR_ERR(fc->fan->pwm);
		goto out_put;
	}
	state.period = fc->fan->pwm->args.period;
	state.polarity = fc->fan->pwm->args.polarity;
	state.usage_power = fc->fan->pwm->state.usage_power;
	ret = fan_apply(fc->fan->pwm, &state);
out_put:
	of_node_put(child);
	return ret;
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
	if (fan->irq < 0) {
		ret = fan->irq;
		goto err_gpio;
	}
	ret = request_threaded_irq(fan->irq, fan_speed_irq_proc, NULL, 0x200002,
				   "fan_speed_int", fc);
	if (ret < 0)
		goto err_gpio;
	disable_irq(fan->irq);
	fan->pwm_gpio = of_get_named_gpio(fc->dev->of_node, "fan,pwm-gpio", 0);
	if (fan->pwm_gpio < 0) {
		ret = fan->pwm_gpio;
		goto err_irq;
	}
	gpiod_get_raw_value(gpio_to_desc(fan->pwm_gpio));
	return 0;

err_irq:
	free_irq(fan->irq, fc);
err_gpio:
	gpio_free(fan->speed_gpio);
	return ret;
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
		if (fan_level_set(fan, 0))
			goto out;
		msleep(50);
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

static int nb_fan_probe_locked(struct platform_device *pdev)
{
	struct fan_chip *fc;
	struct pinctrl *pinctrl;
	struct pinctrl_state *state;
	u32 voltage;
	int ret;

	if (chip)
		return -EBUSY;
	fc = devm_kzalloc(&pdev->dev, sizeof(*fc), GFP_KERNEL);
	if (!fc)
		return -ENOMEM;
	fc->dev = &pdev->dev;
	fc->supply = regulator_get(fc->dev, "fan,avdd");
	if (IS_ERR(fc->supply))
		return PTR_ERR(fc->supply);
	if (of_property_read_u32(fc->dev->of_node, "fan,voltage", &voltage))
		voltage = 2800000;
	ret = regulator_set_voltage(fc->supply, voltage, voltage);
	if (ret)
		goto err_supply;
	ret = regulator_is_enabled(fc->supply);
	if (ret < 0)
		goto err_supply;
	pinctrl = devm_pinctrl_get(fc->dev);
	if (IS_ERR_OR_NULL(pinctrl)) {
		ret = IS_ERR(pinctrl) ? PTR_ERR(pinctrl) : -ENODEV;
		goto err_supply;
	}
	state = pinctrl_lookup_state(pinctrl, "default");
	if (IS_ERR_OR_NULL(state)) {
		ret = IS_ERR(state) ? PTR_ERR(state) : -ENODEV;
		goto err_supply;
	}
	ret = pinctrl_select_state(pinctrl, state);
	if (ret)
		goto err_supply;
	ret = nb_fan_parse_dt(fc);
	if (ret < 0)
		goto err_supply;
	ret = nb_fan_gpio_proc(fc);
	if (ret)
		goto err_supply;
	mutex_init(&fc->lock);
	hrtimer_init(&fc->fan->timer, CLOCK_MONOTONIC, HRTIMER_MODE_REL);
	fc->fan->timer.function = fan_hrtimer_hander;
	fc->kobj = kobject_create_and_add("fan", kernel_kobj);
	if (!fc->kobj) {
		ret = -ENOMEM;
		goto err_gpio;
	}
	/* Publish the global only while the sysfs callbacks can use it. */
	chip = fc;
	ret = sysfs_create_group(fc->kobj, &chip_attr_group);
	if (ret)
		goto err_kobj;
	platform_set_drvdata(pdev, fc);
	return 0;

err_kobj:
	chip = NULL;
	kobject_put(fc->kobj);
err_gpio:
	hrtimer_cancel(&fc->fan->timer);
	free_irq(fc->fan->irq, fc);
	gpio_free(fc->fan->speed_gpio);
err_supply:
	regulator_put(fc->supply);
	return ret;
}

static int nb_fan_probe(struct platform_device *pdev)
{
	int ret;

	mutex_lock(&fan_bind_lock);
	ret = nb_fan_probe_locked(pdev);
	mutex_unlock(&fan_bind_lock);
	return ret;
}

static void nb_fan_remove(struct platform_device *pdev)
{
	struct fan_chip *fc = platform_get_drvdata(pdev);

	mutex_lock(&fan_bind_lock);
	sysfs_remove_group(fc->kobj, &chip_attr_group);
	hrtimer_cancel(&fc->fan->timer);
	free_irq(fc->fan->irq, fc);
	gpio_free(fc->fan->speed_gpio);
	if (fc->fan->level)
		fan_level_set(fc->fan, 0);
	if (fc->supply_enabled && !regulator_disable(fc->supply))
		fc->supply_enabled = false;
	kobject_put(fc->kobj);
	regulator_put(fc->supply);
	chip = NULL;
	platform_set_drvdata(pdev, NULL);
	mutex_unlock(&fan_bind_lock);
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
