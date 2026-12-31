// SPDX-License-Identifier: GPL-2.0-only
#include "defs.h"

int syna_dev_set_up_input_device(struct syna_tcm *tcm)
{
	struct tcm_dev *dev = tcm->tcm_dev;
	struct device *parent;
	struct input_dev *input;
	int ret;

	if (dev->firmware_mode != 1) {
		printk("\0015[info ] %s: Application firmware not running, current mode: %02x\n",
		       "syna_dev_set_up_input_device", dev->firmware_mode);
		return 0;
	}
	syna_dev_free_input_events(tcm);
	dev = tcm->tcm_dev;
	if (!dev->max_x && !dev->max_y)
		return 0;
	if (tcm->max_x == dev->max_x && tcm->max_y == dev->max_y &&
	    tcm->max_objects == dev->max_objects) {
		if (tcm->max_objects < 11)
			printk("\0015[info ] %s: Input parameters non-changed\n", "syna_dev_check_input_params");
		else
			printk("\0014[warn ] %s: Out of max num objects defined, in app_info: %d\n",
			       "syna_dev_check_input_params", tcm->max_objects);
		return 0;
	}

	mutex_lock(&tcm->input_mutex);
	if (tcm->input) {
		input_unregister_device(tcm->input);
		tcm->input = NULL;
	}
	parent = syna_request_managed_device();
	if (!parent) {
		printk("\0013[error] %s: Invalid managed device\n", "syna_dev_create_input_device");
		ret = -22;
		goto failed;
	}
	input = devm_input_allocate_device(parent);
	if (!input) {
		printk("\0013[error] %s: Fail to allocate input device\n", "syna_dev_create_input_device");
		ret = -19;
		goto failed;
	}
	input->name = "synaptics_tcm_touch";
	input->phys = "synaptics_tcm/touch_input";
	input->id.product = 1;
	input->id.version = 1;
	input->dev.parent = tcm->pdev->dev.parent;
	input_set_drvdata(input, tcm);
	set_bit(INPUT_PROP_DIRECT, input->propbit);
	set_bit(EV_SYN, input->evbit);
	set_bit(EV_KEY, input->evbit);
	set_bit(EV_ABS, input->evbit);
	set_bit(BTN_TOUCH, input->keybit);
	set_bit(BTN_TOOL_FINGER, input->keybit);
	set_bit(KEY_WAKEUP, input->keybit);
	input_set_capability(input, EV_KEY, KEY_WAKEUP);
	input_set_abs_params(input, ABS_MT_POSITION_X, 0, dev->max_x, 0, 0);
	input_set_abs_params(input, ABS_MT_POSITION_Y, 0, dev->max_y, 0, 0);
	input_mt_init_slots(input, dev->max_objects, INPUT_MT_DIRECT);
	input_set_abs_params(input, ABS_MT_TOUCH_MAJOR, 0, 255, 0, 0);
	input_set_abs_params(input, ABS_MT_TOUCH_MINOR, 0, 255, 0, 0);
	tcm->max_x = dev->max_x;
	tcm->max_y = dev->max_y;
	tcm->max_objects = dev->max_objects;
	ret = input_register_device(input);
	if (ret < 0) {
		printk("\0013[error] %s: Fail to register input device\n", "syna_dev_create_input_device");
		input_free_device(input);
		goto failed;
	}
	tcm->input = input;
	ret = syna_tcm_set_report_dispatcher(tcm->tcm_dev, 17, syna_dev_process_touch_report, tcm);
	if (ret < 0)
		printk("\0013[error] %s: Fail to register the touch report handling function\n",
		       "syna_dev_set_up_input_device");
	mutex_unlock(&tcm->input_mutex);
	return 0;
failed:
	printk("\0013[error] %s: Fail to create input device\n", "syna_dev_set_up_input_device");
	mutex_unlock(&tcm->input_mutex);
	return ret;
}
