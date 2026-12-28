#include <linux/module.h>

#include "include/linux/slimbus.h"
#include "slimbus-private.h"
int slim_stream_unprepare_disconnect_port(struct slim_stream_runtime *stream,
                                        bool disconnect_ports, bool is_session_completed) { return -ENOSYS; }
int slim_stream_unprepare(struct slim_stream_runtime *stream) { return -ENOSYS; }
int slim_stream_enable(struct slim_stream_runtime *stream) { return -ENOSYS; }
EXPORT_SYMBOL_GPL(slim_stream_unprepare_disconnect_port);
EXPORT_SYMBOL_GPL(slim_stream_unprepare);
EXPORT_SYMBOL_GPL(slim_stream_enable);
MODULE_LICENSE("GPL");
