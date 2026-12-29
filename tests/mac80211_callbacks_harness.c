// SPDX-License-Identifier: GPL-2.0-only
// Minimal host-side kernel services for selected unmodified mac80211 functions.
#include <assert.h>
#include <errno.h>
#include <limits.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

typedef uint16_t u16;
typedef uint32_t u32;
enum nl80211_tx_power_setting {
    NL80211_TX_POWER_AUTOMATIC, NL80211_TX_POWER_LIMITED, NL80211_TX_POWER_FIXED
};
enum nl80211_band { NX_BAND_FIRST };
enum { NL80211_IFTYPE_STATION = 1, NL80211_IFTYPE_MONITOR = 6,
       NL80211_BAND_S1GHZ = 5, WANT_MONITOR_VIF = 1,
       IEEE80211_SDATA_IN_DRIVER = 1, IEEE80211_UNSET_POWER_LEVEL = INT_MIN };
struct channel { int band; };
struct chanreq { struct { struct channel *chan; } oper; };
struct conf { int txpower, txpower_type; u32 basic_rates; struct chanreq chanreq; };
struct vif { int type; struct conf bss_conf; };
struct ieee80211_link_data { int user_power_level; struct conf *conf; struct ieee80211_sub_if_data *sdata; };
struct ieee80211_sub_if_data {
    struct vif vif;
    struct ieee80211_link_data deflink;
    unsigned flags;
    struct ieee80211_sub_if_data *next;
    struct ieee80211_local *local;
    u32 rc_rateidx_mask[8];
    int recalc_count, recalc_update;
};
struct list_head { struct ieee80211_sub_if_data *first; };
struct ieee80211_supported_band { int n_bitrates; };
struct wiphy { struct ieee80211_local *priv; struct ieee80211_supported_band *bands[8]; };
struct ieee80211_ops { void (*get_txpower)(void); };
struct ieee80211_hw {
    struct wiphy *wiphy;
    struct { int power_level; } conf;
    bool want_monitor;
};
struct ieee80211_local {
    struct ieee80211_hw hw;
    struct ieee80211_ops *ops;
    int user_power_level, hw_conf_count;
    bool emulate_chanctx;
    struct list_head interfaces;
    struct ieee80211_sub_if_data *monitor_sdata;
    int driver_get_count, driver_power, driver_result;
    u16 links_passed, dormant_passed;
    int links_count;
};
struct wireless_dev {
    struct ieee80211_sub_if_data *sdata;
    u16 valid_links;
};
static int warnings;
static void driver_get_marker(void) {}
#define BIT(n) (1UL << (n))
#define WARN_ON(c) ((c) ? (++warnings, 1) : 0)
#define WARN_ON_ONCE(c) WARN_ON(c)
#define IEEE80211_WDEV_TO_SUB_IF(w) ((w)->sdata)
#define MBM_TO_DBM(v) ((v) / 100)
#define lockdep_assert_wiphy(w) ((void)(w))
#define wiphy_priv(w) ((w)->priv)
#define wiphy_dereference(w, p) ((void)(w), (p))
#define ieee80211_hw_check(hw, flag) ((void)(flag), (hw)->want_monitor)
#define list_for_each_entry(pos, head, member) \
    for ((pos) = (head)->first; (pos); (pos) = (pos)->next)
#define sdata_dbg(s, ...) ((void)(s))
static void ieee80211_recalc_txpower(struct ieee80211_sub_if_data *s, bool update)
{
    s->recalc_count++;
    s->recalc_update = update;
}
static void ieee80211_hw_conf_chan(struct ieee80211_local *local)
{
    local->hw_conf_count++;
}
static int drv_get_txpower(struct ieee80211_local *local,
                           struct ieee80211_sub_if_data *s, int *dbm)
{
    (void)s;
    local->driver_get_count++;
    *dbm = local->driver_power;
    return local->driver_result;
}
static int ieee80211_vif_set_links(struct ieee80211_sub_if_data *s, u16 links, u16 dormant)
{
    s->local->links_count++;
    s->local->links_passed = links;
    s->local->dormant_passed = dormant;
    return 0;
}

// Generated directly from the selected candidate source files.
#include "nx_mac_functions.inc"

static void test_power(void)
{
    struct ieee80211_local local = {0};
    struct wiphy phy = {.priv = &local};
    struct ieee80211_sub_if_data sta = {.local = &local}, ap = {.local = &local};
    struct ieee80211_sub_if_data monitor = {.local = &local};
    struct wireless_dev wdev = {.sdata = &sta}, mwdev = {.sdata = &monitor};
    struct ieee80211_ops ops = {.get_txpower = driver_get_marker};
    local.ops = &ops;
    local.hw.wiphy = &phy;
    local.interfaces.first = &sta;
    sta.next = &ap;
    monitor.vif.type = NL80211_IFTYPE_MONITOR;
    local.monitor_sdata = &monitor;
    local.emulate_chanctx = true;
    local.user_power_level = 10;
    sta.vif.bss_conf.txpower = 17;
    local.hw.conf.power_level = 19;
    assert(ieee80211_set_tx_power(&phy, &wdev, NL80211_TX_POWER_FIXED, 1550) == -EOPNOTSUPP);
    assert(ieee80211_set_tx_power(&phy, &wdev, NL80211_TX_POWER_FIXED, -100) == -EOPNOTSUPP);
    assert(ieee80211_set_tx_power(&phy, &wdev, NL80211_TX_POWER_FIXED, 1500) == 0);
    assert(sta.deflink.user_power_level == 15 && sta.recalc_count == 1 && sta.recalc_update);
    assert(local.user_power_level == 10 && local.hw_conf_count == 0);
    assert(ieee80211_set_tx_power(&phy, &mwdev, NL80211_TX_POWER_AUTOMATIC, 0) == -EOPNOTSUPP);
    local.hw.want_monitor = true;
    local.monitor_sdata = NULL;
    assert(ieee80211_set_tx_power(&phy, &mwdev, NL80211_TX_POWER_AUTOMATIC, 0) == -EOPNOTSUPP);
    local.monitor_sdata = &monitor;
    assert(ieee80211_set_tx_power(&phy, &mwdev, NL80211_TX_POWER_AUTOMATIC, 0) == 0);
    assert(monitor.deflink.user_power_level == INT_MIN && monitor.recalc_count == 1);
    ap.next = &monitor;
    assert(ieee80211_set_tx_power(&phy, NULL, NL80211_TX_POWER_LIMITED, 1200) == 0);
    assert(local.user_power_level == 12 && local.hw_conf_count == 1);
    assert(sta.deflink.user_power_level == 12 && ap.deflink.user_power_level == 12);
    assert(ieee80211_set_tx_power(&phy, NULL, NL80211_TX_POWER_LIMITED, 1200) == 0);
    assert(local.hw_conf_count == 1);
    assert(ieee80211_set_tx_power(&phy, NULL, NL80211_TX_POWER_AUTOMATIC, 0) == 0);
    assert(local.user_power_level == INT_MIN && local.hw_conf_count == 2);

    int dbm = 0;
    local.driver_power = 23;
    sta.flags = 0;
    assert(ieee80211_get_tx_power(&phy, &wdev, &dbm) == 0 && dbm == 19);
    assert(local.driver_get_count == 0);
    sta.flags = IEEE80211_SDATA_IN_DRIVER;
    assert(ieee80211_get_tx_power(&phy, &wdev, &dbm) == 0 && dbm == 23);
    assert(local.driver_get_count == 1);
    local.emulate_chanctx = false;
    sta.flags = 0;
    sta.vif.bss_conf.txpower = INT_MIN;
    assert(ieee80211_get_tx_power(&phy, &wdev, &dbm) == -EINVAL);
    sta.vif.bss_conf.txpower = 17;
    assert(ieee80211_get_tx_power(&phy, &wdev, &dbm) == 0 && dbm == 17);
    sta.flags = IEEE80211_SDATA_IN_DRIVER;
    local.driver_result = -EIO;
    assert(ieee80211_get_tx_power(&phy, &wdev, &dbm) == -EIO);
    puts("power paths passed");
}

static void test_links(void)
{
    struct ieee80211_local local = {0};
    struct ieee80211_sub_if_data s = {.local = &local};
    struct wireless_dev w = {.sdata = &s, .valid_links = 0x89};
    struct wiphy phy = {0};
    ieee80211_del_intf_link(&phy, &w, 3);
    assert(local.links_count == 1 && local.links_passed == 0x81);
    assert(local.dormant_passed == 0 && w.valid_links == 0x89);
    ieee80211_del_intf_link(&phy, &w, 0);
    assert(local.links_passed == 0x88 && w.valid_links == 0x89);
    puts("link deletion paths passed");
}

static void test_rates(void)
{
    struct ieee80211_supported_band band = {.n_bitrates = 8};
    struct wiphy phy = {0};
    struct ieee80211_local local = {.hw = {.wiphy = &phy}};
    struct ieee80211_sub_if_data s = {.local = &local};
    struct channel chan = {.band = 1};
    struct conf conf = {.basic_rates = 0x03, .chanreq = {.oper = {.chan = &chan}}};
    struct ieee80211_link_data link = {.sdata = &s, .conf = &conf};
    phy.bands[1] = &band;
    s.rc_rateidx_mask[1] = 0x02;
    ieee80211_check_rate_mask(&link);
    assert(s.rc_rateidx_mask[1] == 0x02);
    s.rc_rateidx_mask[1] = 0x80;
    ieee80211_check_rate_mask(&link);
    assert(s.rc_rateidx_mask[1] == 0xff);
    chan.band = NL80211_BAND_S1GHZ;
    s.rc_rateidx_mask[1] = 0x80;
    ieee80211_check_rate_mask(&link);
    assert(s.rc_rateidx_mask[1] == 0x80);
    chan.band = 1;
    conf.basic_rates = 0;
    ieee80211_check_rate_mask(&link);
    assert(warnings == 1 && s.rc_rateidx_mask[1] == 0x80);
    conf.chanreq.oper.chan = NULL;
    ieee80211_check_rate_mask(&link);
    assert(warnings == 2 && s.rc_rateidx_mask[1] == 0x80);
    puts("rate mask paths passed");
}

int main(void)
{
    test_power();
    test_links();
    test_rates();
    return 0;
}
