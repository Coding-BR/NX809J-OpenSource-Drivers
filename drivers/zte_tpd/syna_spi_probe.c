// SPDX-License-Identifier: GPL-2.0-only
#include <linux/err.h>
#include <linux/regulator/consumer.h>
#include "defs.h"

extern int syna_spi_get_gpio(unsigned int gpio, int output,
			     unsigned int state, char *label);

static char io_label[16], vdd_label[16], avdd_label[16];
static char reset_label[16], irq_label[16];
static bool io_requested, vdd_requested, avdd_requested;
static bool reset_requested, irq_requested;

static void read_u32_if_present(struct device_node *np, const char *name,
				u32 *value)
{
	u32 result;

	if (!of_property_read_u32(np, name, &result))
		*value = result;
}

static void syna_spi_parse_dt(struct syna_hw_interface *hw,
			      struct device_node *np)
{
	u32 flags;
	u32 chunks[2];
	u32 turnaround[2];
	u32 delays[3];

	hw->irq_gpio = of_get_named_gpio(np, "synaptics,irq-gpio", 0);
	hw->irq_flags = 0x2008;
	if (!of_property_read_u32(np, "synaptics,irq-flags", &flags))
		hw->irq_flags = (long)(s32)flags;
	hw->irq_on_state = 0;
	if (!of_property_read_u32(np, "synaptics,irq-on-state", &flags))
		hw->irq_on_state = flags;
	hw->power_on_state = 1;
	read_u32_if_present(np, "synaptics,power-on-state", &hw->power_on_state);
	hw->power_delay_ms = 0;
	read_u32_if_present(np, "synaptics,power-delay-ms", &hw->power_delay_ms);
	hw->vdd_control = 0;
	read_u32_if_present(np, "synaptics,vdd-control", &hw->vdd_control);
	hw->vdd_name = NULL;
	of_property_read_string(np, "synaptics,vdd-name", &hw->vdd_name);
	hw->vdd_gpio = of_get_named_gpio(np, "synaptics,vdd-gpio", 0);
	hw->vdd_on_delay_ms = 0;
	hw->vdd_off_delay_ms = 0;
	read_u32_if_present(np, "synaptics,vdd-power-on-delay-ms", &hw->vdd_on_delay_ms);
	read_u32_if_present(np, "synaptics,vdd-power-off-delay-ms", &hw->vdd_off_delay_ms);
	hw->avdd_control = 0;
	read_u32_if_present(np, "synaptics,vio-control", &hw->avdd_control);
	hw->avdd_name = NULL;
	of_property_read_string(np, "synaptics,avdd-name", &hw->avdd_name);
	hw->avdd_gpio = of_get_named_gpio(np, "synaptics,vio-gpio", 0);
	hw->avdd_on_delay_ms = 0;
	hw->avdd_off_delay_ms = 0;
	read_u32_if_present(np, "synaptics,vio-power-on-delay-ms", &hw->avdd_on_delay_ms);
	read_u32_if_present(np, "synaptics,vio-power-off-delay-ms", &hw->avdd_off_delay_ms);
	hw->reset_gpio = of_get_named_gpio(np, "synaptics,reset-gpio", 0);
	hw->reset_on_state = 0;
	if (!of_property_read_u32(np, "synaptics,reset-on-state", &flags))
		hw->reset_on_state = flags;
	read_u32_if_present(np, "synaptics,reset-active-ms", &hw->reset_active_ms);
	read_u32_if_present(np, "synaptics,reset-delay-ms", &hw->reset_delay_ms);
	hw->io_switch_gpio = of_get_named_gpio(np, "synaptics,io-switch-gpio", 0);
	read_u32_if_present(np, "synaptics,io-switch-state", &hw->io_switch_state);
	hw->spi_byte_delay_us = 0;
	hw->spi_block_delay_us = 0;
	hw->spi_mode = 0;
	read_u32_if_present(np, "synaptics,spi-byte-delay-us", &hw->spi_byte_delay_us);
	read_u32_if_present(np, "synaptics,spi-block-delay-us", &hw->spi_block_delay_us);
	read_u32_if_present(np, "synaptics,spi-mode", &hw->spi_mode);
	if (!of_property_read_u32_array(np, "synaptics,chunks", chunks, 2)) {
		hw->tcm_platform.rd_chunk_size = chunks[0];
		hw->tcm_platform.wr_chunk_size = chunks[1];
	}
	/* The original checks the first spelling and reads the second. */
	if (of_find_property(np, "synaptics,flash-access-delay-us", NULL) &&
	    !of_property_read_u32_array(np, "synaptics,flash-access-delay-usy", delays, 3))
		memcpy(hw->flash_access_delay_us, delays, sizeof(delays));
	read_u32_if_present(np, "synaptics,command-timeout-ms", &hw->command_timeout_ms);
	read_u32_if_present(np, "synaptics,command-polling-ms", &hw->command_polling_ms);
	if (!of_property_read_u32_array(np, "synaptics,command-turnaround-us", turnaround, 2))
		memcpy(hw->command_turnaround_us, turnaround, sizeof(turnaround));
	read_u32_if_present(np, "synaptics,command-retry-ms", &hw->command_retry_ms);
	read_u32_if_present(np, "synaptics,fw-switch-delay-ms", &hw->fw_switch_delay_ms);
}

void syna_spi_release_resources(struct syna_hw_interface *hw)
{
	if (irq_requested)
		gpio_free(hw->irq_gpio);
	if (reset_requested)
		gpio_free(hw->reset_gpio);
	if (io_requested)
		gpio_free(hw->io_switch_gpio);
	if (avdd_requested)
		gpio_free(hw->avdd_gpio);
	if (vdd_requested)
		gpio_free(hw->vdd_gpio);
	irq_requested = reset_requested = io_requested = false;
	avdd_requested = vdd_requested = false;
	if (!IS_ERR_OR_NULL(hw->avdd_reg))
		devm_regulator_put(hw->avdd_reg);
	if (!IS_ERR_OR_NULL(hw->vdd_reg))
		devm_regulator_put(hw->vdd_reg);
	hw->avdd_reg = NULL;
	hw->vdd_reg = NULL;
}

static int request_pin(int gpio, int output, unsigned int state,
		       char *label, bool *requested)
{
	int ret;

	if (gpio == -EPROBE_DEFER)
		return -EPROBE_DEFER;
	if (!gpio_is_valid(gpio) || gpio == 0)
		return 0;
	ret = syna_spi_get_gpio(gpio, output, state, label);
	if (!ret)
		*requested = true;
	return ret;
}

int syna_spi_probe(struct spi_device *spi)
{
	struct syna_hw_interface *hw = &syna_spi_hw_if;
	struct device_node *np = spi->dev.of_node;
	int ret;

	if (!np)
		return -ENODEV;
	syna_spi_parse_dt(hw, np);
	syna_ts_check_dt(&spi->dev);
	hw->spi = spi;
	hw->tcm_platform.owner = hw;
	syna_spi_device.dev.parent = &spi->dev;
	syna_spi_device.dev.platform_data = hw;

	if (!hw->avdd_control && hw->avdd_name && *hw->avdd_name)
		hw->avdd_control = 1;
	if (!hw->vdd_control && hw->vdd_name && *hw->vdd_name)
		hw->vdd_control = 1;
	if (hw->avdd_control == 1) {
		if (!hw->avdd_name || !*hw->avdd_name) {
			ret = -ENODEV;
			goto fail;
		}
		hw->avdd_reg = devm_regulator_get(&spi->dev, hw->avdd_name);
		if (IS_ERR(hw->avdd_reg)) {
			ret = PTR_ERR(hw->avdd_reg);
			hw->avdd_reg = NULL;
			goto fail;
		}
	} else if (hw->avdd_control > 1) {
		ret = request_pin(hw->avdd_gpio, 1, !hw->power_on_state,
				  avdd_label, &avdd_requested);
		if (ret)
			goto fail;
	}
	if (hw->vdd_control == 1) {
		if (!hw->vdd_name || !*hw->vdd_name) {
			ret = -ENODEV;
			goto fail;
		}
		hw->vdd_reg = devm_regulator_get(&spi->dev, hw->vdd_name);
		if (IS_ERR(hw->vdd_reg)) {
			ret = PTR_ERR(hw->vdd_reg);
			hw->vdd_reg = NULL;
			goto fail;
		}
	} else if (hw->vdd_control > 1) {
		ret = request_pin(hw->vdd_gpio, 1, !hw->power_on_state,
				  vdd_label, &vdd_requested);
		if (ret)
			goto fail;
	}

	mutex_init(&hw->bus_mutex);
	mutex_init(&hw->irq_en_mutex);
	spi->bits_per_word = 8;
	if (hw->spi_mode <= 3)
		spi->mode = hw->spi_mode;
	ret = spi_setup(spi);
	if (ret)
		goto fail;
	spi->controller_data = devm_kzalloc(&spi->dev, sizeof(u64), GFP_KERNEL);
	if (!spi->controller_data) {
		ret = -ENOMEM;
		goto fail;
	}
	*(u32 *)spi->controller_data = 1022;
	ret = request_pin(hw->io_switch_gpio, 1, hw->io_switch_state,
			  io_label, &io_requested);
	if (ret)
		goto fail;
	ret = request_pin(hw->reset_gpio, 1, hw->reset_on_state,
			  reset_label, &reset_requested);
	if (ret)
		goto fail;
	ret = request_pin(hw->irq_gpio, 0, 0, irq_label, &irq_requested);
	if (ret)
		goto fail;
	return 0;

fail:
	syna_spi_release_resources(hw);
	hw->spi = NULL;
	return ret;
}
