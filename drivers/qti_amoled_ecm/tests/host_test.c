#include <assert.h>
#include <stdbool.h>
#include <stdio.h>
#include "constants.inc"
struct panel_event_notification { enum panel_event_notification_type notif_type; };
struct amoled_ecm { void *dev; bool enable, reenable; };
static int enable_calls, disable_calls, result;
static int amoled_ecm_enable(struct amoled_ecm *ecm)
{ (void)ecm; enable_calls++; return result; }
static int amoled_ecm_disable(struct amoled_ecm *ecm)
{ (void)ecm; disable_calls++; return result; }
#define dev_err(...) ((void)0)
#define dev_dbg(...) ((void)0)
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wunused-parameter"
#include "functions.inc"
#pragma GCC diagnostic pop
int main(void)
{
    struct amoled_ecm ecm = { .enable = true };
    struct panel_event_notification event = { .notif_type = DRM_PANEL_EVENT_BLANK };
    panel_event_notifier_callback(0, NULL, &ecm);
    assert(!enable_calls && !disable_calls);
    panel_event_notifier_callback(0, &event, &ecm);
    assert(disable_calls == 1 && ecm.reenable);
    event.notif_type = DRM_PANEL_EVENT_UNBLANK;
    panel_event_notifier_callback(0, &event, &ecm);
    assert(enable_calls == 1 && !ecm.reenable);
    panel_event_notifier_callback(0, &event, &ecm);
    assert(enable_calls == 1);
    event.notif_type = DRM_PANEL_EVENT_BLANK;
    result = -1;
    panel_event_notifier_callback(0, &event, &ecm);
    assert(disable_calls == 2 && !ecm.reenable);
    ecm.reenable = true;
    event.notif_type = DRM_PANEL_EVENT_UNBLANK;
    panel_event_notifier_callback(0, &event, &ecm);
    assert(enable_calls == 2 && ecm.reenable);
    event.notif_type = DRM_PANEL_EVENT_NONE;
    panel_event_notifier_callback(0, &event, &ecm);
    assert(enable_calls == 2 && disable_calls == 2);
    puts("PASS: 7 simulated AMOLED panel event checks");
}
