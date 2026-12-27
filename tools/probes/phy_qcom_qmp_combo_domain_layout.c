#include <linux/module.h>
#include <linux/pm_domain.h>
const unsigned long domain_layout[] = {
 offsetof(struct device, pm_domain),
 sizeof(struct dev_pm_domain),
 offsetof(struct generic_pm_domain, domain),
 offsetof(struct generic_pm_domain, flags),
 offsetof(struct generic_pm_domain, flags) - offsetof(struct generic_pm_domain, domain),
 sizeof(struct device),
};
MODULE_LICENSE("GPL");
