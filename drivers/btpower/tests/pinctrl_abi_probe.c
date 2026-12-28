/* Offline type probe only. Never load this module. */
#include <linux/module.h>
#include <linux/types.h>
#include "../qcom-pinctrl.h"
int msm_gpio_mpm_wake_set(unsigned int gpio, bool enable) { return -ENOSYS; }
EXPORT_SYMBOL(msm_gpio_mpm_wake_set);
MODULE_LICENSE("GPL");
