#include <assert.h>
#include <stdio.h>
#include <stddef.h>
struct device { int unused; };
struct wcd939x_slave_priv { int (*rst_notify)(void *); void *slv_handle; };
struct swr_device { struct device dev; struct wcd939x_slave_priv *data; };
static struct wcd939x_slave_priv *swr_get_dev_data(struct swr_device *d) { return d->data; }
#define dev_dbg(...) ((void)0)
#include "functions.inc"
static int callback(void *p) { return p!=NULL; }
int main(void) {
    struct wcd939x_slave_priv priv={0};
    struct swr_device dev={0};
    assert(wcd939x_slave_register_notify(&dev,callback,&priv)==0);
    dev.data=&priv;
    assert(wcd939x_slave_register_notify(&dev,callback,&priv)==1);
    assert(priv.rst_notify==callback && priv.slv_handle==&priv);
    assert(priv.rst_notify(priv.slv_handle)==1);
    puts("PASS: 4 simulated WCD939x notification checks");
    return 0;
}
