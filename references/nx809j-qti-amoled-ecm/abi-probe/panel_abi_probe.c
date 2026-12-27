#include <linux/module.h>
#include "panel_event_notifier.h"
void *panel_event_notifier_register(enum panel_event_notifier_tag tag,
        enum panel_event_notifier_client client_handle, struct drm_panel *panel,
        panel_event_notifier_handler notif_handler, void *pvt_data)
{ return NULL; }
EXPORT_SYMBOL(panel_event_notifier_register);
void panel_event_notifier_unregister(void *cookie) {}
EXPORT_SYMBOL(panel_event_notifier_unregister);
MODULE_LICENSE("GPL");
