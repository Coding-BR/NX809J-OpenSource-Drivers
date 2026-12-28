/* Type-only probe. Parameter names follow the provider definition. Never load. */
#include <linux/module.h>
#include <linux/ipc_logging.h>
void *ipc_log_context_create(int max_num_pages, const char *mod_name,
                             uint32_t feature_version) { return NULL; }
EXPORT_SYMBOL(ipc_log_context_create);
int ipc_log_context_destroy(void *ctxt) { return 0; }
EXPORT_SYMBOL(ipc_log_context_destroy);
int ipc_log_string(void *ilctxt, const char *fmt, ...) { return 0; }
EXPORT_SYMBOL(ipc_log_string);
MODULE_LICENSE("GPL");
