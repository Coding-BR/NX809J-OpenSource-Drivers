// Type-only CRC probe. This object must never be installed as a module.
#include <linux/module.h>
#include "walt.h"
void sched_walt_oscillate(unsigned int busy_cpu) {}
EXPORT_SYMBOL_GPL(sched_walt_oscillate);
