#include <assert.h>
#include <stdio.h>
#include <stddef.h>
struct module { int unused; };
struct driver { struct module *owner; };
struct device { struct driver *driver; };
struct usb_repeater { struct device *dev; };
static struct module owner;
static struct driver driver;
static struct device device = { .driver = &driver };
static struct usb_repeater repeater = { .dev = &device };
static int devices, modules;
static void put_device(struct device *p) { assert(p == &device); devices++; }
static void module_put(struct module *p) { assert(p == &owner); modules++; }
#include "functions.inc"
int main(void) {
    usb_put_repeater(NULL);
    assert(devices == 0 && modules == 0);
    device.driver = NULL;
    usb_put_repeater(&repeater);
    assert(devices == 1 && modules == 0);
    device.driver = &driver;
    usb_put_repeater(&repeater);
    assert(devices == 2 && modules == 0);
    driver.owner = &owner;
    usb_put_repeater(&repeater);
    assert(devices == 3 && modules == 1);
    puts("PASS: 4 simulated USB repeater reference checks");
    return 0;
}
