#ifndef HOST_STUBS_H
#define HOST_STUBS_H
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <stdbool.h>

typedef uint32_t u32;
struct list_head { struct list_head *next, *prev; };
struct notifier_block { int (*notifier_call)(struct notifier_block *, unsigned long, void *); };
struct property { const char *name; u32 value; bool valid; struct property *next; };
struct device_node { struct property *properties; };
struct device { struct device_node *of_node; void *resources; };

#define GFP_KERNEL 0
#define NOTIFY_DONE 0
#define container_of(p, t, m) ((t *)((char *)(p) - offsetof(t, m)))
#define INIT_LIST_HEAD(h) do { (h)->next = (h); (h)->prev = (h); } while (0)
#define list_for_each_entry(p, h, m) \
 for (p = container_of((h)->next, __typeof__(*p), m); &(p)->m != (h); \
      p = container_of((p)->m.next, __typeof__(*p), m))
static inline void list_add_tail(struct list_head *n, struct list_head *h)
{
 n->next = h; n->prev = h->prev; h->prev->next = n; h->prev = n;
}
#define for_each_property_of_node(n, p) \
 for (p = (n) ? (n)->properties : NULL; p; p = p->next)
static inline int of_property_read_u32(struct device_node *n, const char *name, u32 *v)
{
 struct property *p;
 for_each_property_of_node(n, p)
  if (!strcmp(p->name, name)) { if (!p->valid) return -EINVAL; *v = p->value; return 0; }
 return -EINVAL;
}
void *devm_kzalloc(struct device *, size_t, int);
void devm_kfree(struct device *, void *);
const char *kstrdup_const(const char *, int);
void kfree_const(const void *);
void host_dev_err(struct device *, const char *, ...);
#define dev_err(...) host_dev_err(__VA_ARGS__)
int register_reboot_notifier(struct notifier_block *);
int unregister_reboot_notifier(struct notifier_block *);
void *__devres_alloc_node(void (*)(struct device *, void *), size_t, int);
#define devres_alloc(fn, n, flags) __devres_alloc_node(fn, n, flags)
void devres_free(void *);
void devres_add(struct device *, void *);
int devres_release(struct device *, void (*)(struct device *, void *),
                   int (*)(struct device *, void *, void *), void *);
static inline int host_warn_on(int condition) { return condition; }
#define WARN_ON(x) host_warn_on(!!(x))
#define EXPORT_SYMBOL_GPL(x)
#define MODULE_AUTHOR(x)
#define MODULE_DESCRIPTION(x)
#define MODULE_LICENSE(x)
#define MODULE_VERSION(x)
#endif
