#include "host_stubs.h"
#include "../rmnet_ctl_client.c"
#include "../rmnet_ctl_ipa.c"
int host_rcu_depth, host_log_count, host_debug_create, host_debug_remove;
static int ready_rc, register_rc, transmit_rc, registered, unregistered, received, sent;
static void (*ready_callback)(void *);
static void *ready_data;
int ipa_register_ipa_ready_cb(void (*cb)(void *), void *data) {
 ready_callback=cb; ready_data=data; return ready_rc;
}
int ipa_register_rmnet_ctl_cb(void (*a)(void *), void *ad, void (*b)(void *), void *bd,
                             void (*c)(void *, void *), void *cd) {
 assert(a && b && c && ad==bd && bd==cd); registered++;
 if (!register_rc) a(ad);
 return register_rc;
}
int ipa_unregister_rmnet_ctl_cb(void) {
 unregistered++; rmnet_ctl_remove(&ctl_ipa_dev); return 0;
}
int ipa_rmnet_ctl_xmit(struct sk_buff *s) {
 assert(s); sent++; if (!transmit_rc) kfree_skb(s); return transmit_rc;
}
static void rx_hook(struct sk_buff *s) {
 assert(s->protocol==htons(ETH_P_MAP)); received++; kfree_skb(s);
}
static struct sk_buff *packet(void) {
 struct sk_buff *s=alloc_skb(4,GFP_ATOMIC);
 assert(s); skb_put_data(s,"test",4); return s;
}
int main(void) {
 struct rmnet_ctl_client_hooks hooks={ .ctl_dl_client_hook=rx_hook };
 struct rmnet_ctl_client_if *api=rmnet_ctl_if();
 void *client;
 u64 stats[5]={0};
 struct sk_buff *s;
 int checks=0;
#define CHECK(x) do { assert(x); checks++; } while (0)
 CHECK(api && api->reg && api->dereg && api->send && api->log);
 CHECK(rmnet_ctl_init()==0 && ready_callback);
 CHECK(!rmnet_ctl_ipa_registered);
 ready_callback(ready_data);
 CHECK(registered==1 && rmnet_ctl_ipa_registered);
 CHECK(api->reg(NULL)==NULL);
 client=api->reg(&hooks); CHECK(client && host_debug_create==1);
 CHECK(api->reg(&hooks)==NULL);
 rmnet_ctl_dl_callback(&ctl_ipa_dev,packet()); CHECK(received==1);
 rmnet_ctl_endpoint_post("abc",3); CHECK(received==2);
 s=packet(); CHECK(api->send(client,s)==0 && sent==1);
 transmit_rc=-EAGAIN; s=packet(); CHECK(api->send(client,s)==-EAGAIN && sent==2); kfree_skb(s);
 CHECK(rmnet_ctl_get_stats(stats,5)==5);
 CHECK(stats[0]==1 && stats[2]==1 && stats[3]==1);
 CHECK(api->dereg((void *)1)==-EINVAL);
 CHECK(api->dereg(client)==0 && host_debug_remove==1);
 rmnet_ctl_dl_callback(&ctl_ipa_dev,packet()); CHECK(received==2);
 rmnet_ctl_exit(); CHECK(unregistered==1 && !rmnet_ctl_ipa_registered);
 CHECK(!host_rcu_depth);
 ready_rc=-EEXIST; register_rc=-ENXIO;
 CHECK(rmnet_ctl_init()==0 && registered==2 && !rmnet_ctl_ipa_registered);
 rmnet_ctl_exit(); CHECK(unregistered==1);
 CHECK(host_log_count>0);
 printf("PASS: %d simulated RMNET control lifecycle checks\n",checks);
 return 0;
}
