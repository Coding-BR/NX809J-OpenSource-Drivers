#include <assert.h>
#include <stdbool.h>
#include <errno.h>
#include <stdio.h>
struct device { int unused; };
struct lpass_cdc_rx_macro_priv { bool is_ear_mode_on; };
struct snd_soc_component { struct lpass_cdc_rx_macro_priv *priv; };
struct snd_kcontrol { struct snd_soc_component *component; };
struct snd_ctl_elem_value { union { struct { long value[1]; } integer; } value; };
static struct snd_soc_component *snd_soc_kcontrol_component(struct snd_kcontrol *k)
{ return k->component; }
static bool lpass_cdc_rx_macro_get_data(struct snd_soc_component *c, struct device **dev,
        struct lpass_cdc_rx_macro_priv **priv, const char *name)
{
    (void)name;
    if (!c || !c->priv) return false;
    *dev = NULL; *priv = c->priv;
    return true;
}
#include "functions.inc"
int main(void)
{
    struct lpass_cdc_rx_macro_priv p = {0};
    struct snd_soc_component c = {&p};
    struct snd_kcontrol k = {&c}, bad = {NULL};
    struct snd_ctl_elem_value v = {0};
    assert(lpass_cdc_rx_macro_get_ear_mode(&bad, &v) == -EINVAL);
    assert(lpass_cdc_rx_macro_put_ear_mode(&bad, &v) == -EINVAL);
    assert(lpass_cdc_rx_macro_get_ear_mode(&k, &v) == 0 && v.value.integer.value[0] == 0);
    v.value.integer.value[0] = 1;
    assert(lpass_cdc_rx_macro_put_ear_mode(&k, &v) == 0 && p.is_ear_mode_on);
    v.value.integer.value[0] = 0;
    assert(lpass_cdc_rx_macro_get_ear_mode(&k, &v) == 0 && v.value.integer.value[0] == 1);
    v.value.integer.value[0] = 0;
    assert(lpass_cdc_rx_macro_put_ear_mode(&k, &v) == 0 && !p.is_ear_mode_on);
    puts("PASS: 6 simulated LPASS RX ear mode checks");
}
