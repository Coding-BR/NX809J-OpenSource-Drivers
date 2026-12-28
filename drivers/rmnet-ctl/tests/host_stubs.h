/* Host-only kernel and IPA stubs for exercising the unmodified driver source. */
#ifndef RMNET_CTL_HOST_STUBS_H
#define RMNET_CTL_HOST_STUBS_H
#include <assert.h>
#include <errno.h>
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <arpa/inet.h>
typedef uint8_t u8;
typedef uint64_t u64;
typedef unsigned short umode_t;
typedef struct { int held; } spinlock_t;
#define DEFINE_SPINLOCK(n) spinlock_t n = {0}
#define GFP_KERNEL 0
#define GFP_ATOMIC 1
#define ETH_P_MAP 0x00f9
#define unlikely(x) (x)
#define min(a,b) ((a) < (b) ? (a) : (b))
#define EXPORT_SYMBOL(x)
#define MODULE_DESCRIPTION(x)
#define MODULE_LICENSE(x)
#define module_init(x)
#define module_exit(x)
#define __init
#define __exit
#define __rcu
#define RCU_INIT_POINTER(p,v) ((p) = (v))
#define rcu_assign_pointer(p,v) ((p) = (__typeof__(p))(v))
#define container_of(p,t,m) ((t *)((char *)(p) - offsetof(t,m)))
#define rcu_dereference(p) (p)
#define pr_info(...) ((void)0)
#define pr_err(...) ((void)0)
struct dentry { int marker; };
struct sk_buff { unsigned char data[512]; unsigned int len; unsigned short protocol; };
extern int host_rcu_depth, host_log_count, host_debug_create, host_debug_remove;
static inline void spin_lock(spinlock_t *s) { assert(!s->held); s->held = 1; }
static inline void spin_unlock(spinlock_t *s) { assert(s->held); s->held = 0; }
#define spin_lock_bh spin_lock
#define spin_unlock_bh spin_unlock
#define spin_lock_init(s) ((s)->held = 0)
static inline void rcu_read_lock(void) { host_rcu_depth++; }
static inline void rcu_read_unlock(void) { assert(host_rcu_depth > 0); host_rcu_depth--; }
static inline void synchronize_rcu(void) { assert(!host_rcu_depth); }
static inline void *kzalloc(size_t n, int flags) { (void)flags; return calloc(1,n); }
static inline void kfree(void *p) { free(p); }
static inline struct sk_buff *alloc_skb(size_t n, int flags) {
 (void)flags; return n <= 512 ? calloc(1,sizeof(struct sk_buff)) : NULL;
}
static inline void skb_put_data(struct sk_buff *s, const void *p, size_t n) {
 assert(s->len+n <= sizeof(s->data)); memcpy(s->data+s->len,p,n); s->len += n;
}
static inline void kfree_skb(struct sk_buff *s) { free(s); }
static inline void *debugfs_create_dir(const char *n, void *p) {
 static struct dentry d; (void)n; (void)p; host_debug_create++; return &d;
}
#define IS_ERR_OR_NULL(p) (!(p))
static inline void debugfs_create_u8(const char *n, umode_t m, void *d, u8 *v) {
 (void)n; (void)m; (void)d; (void)v;
}
static inline void debugfs_remove_recursive(void *d) { if (d) host_debug_remove++; }
static inline void *ipc_log_context_create(int n, const char *name, unsigned int version) {
 static int ctx; (void)n; (void)name; (void)version; return &ctx;
}
static inline void ipc_log_context_destroy(void *p) { (void)p; }
static inline void ipc_log_string(void *p, const char *fmt, ...) {
 assert(p && fmt); host_log_count++;
}
#endif
