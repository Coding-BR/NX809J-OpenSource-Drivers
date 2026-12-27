#include <assert.h>
#include <stdio.h>
#include <stddef.h>
struct usb_redriver {
    int (*release_usb_lanes)(struct usb_redriver *, int, int);
    int (*notify_connect)(struct usb_redriver *, int);
    int (*notify_disconnect)(struct usb_redriver *);
    int (*gadget_pullup_enter)(struct usb_redriver *, int);
    int (*gadget_pullup_exit)(struct usb_redriver *, int);
    int (*host_powercycle)(struct usb_redriver *);
};
static struct usb_redriver device;
static int calls;
static int lanes(struct usb_redriver *p, int orientation, int count) {
    assert(p == &device && orientation == 1 && count == 2);
    calls++; return 0;
}
static int one(struct usb_redriver *p, int value) {
    assert(p == &device && value == 1);
    calls++; return 0;
}
static int zero(struct usb_redriver *p) {
    assert(p == &device);
    calls++; return 0;
}
#include "functions.inc"
static void dispatch(struct usb_redriver *p) {
    usb_redriver_release_lanes(p, 1, 2);
    usb_redriver_notify_connect(p, 1);
    usb_redriver_notify_disconnect(p);
    usb_redriver_gadget_pullup_enter(p, 1);
    usb_redriver_gadget_pullup_exit(p, 1);
    usb_redriver_host_powercycle(p);
}
int main(void) {
    dispatch(NULL);
    assert(calls == 0);
    dispatch(&device);
    assert(calls == 0);
    device = (struct usb_redriver){lanes, one, zero, one, one, zero};
    dispatch(&device);
    assert(calls == 6);
    puts("PASS: 18 simulated USB redriver callback checks");
    return 0;
}
