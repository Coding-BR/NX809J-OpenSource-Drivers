#include "host_stubs.h"
#include <assert.h>
#include <stdio.h>
#include <stddef.h>
#include "../reboot-mode.c"

struct allocation { void *ptr; struct allocation *next; };
struct resource {
 struct resource *next;
 void (*release)(struct device *, void *);
 max_align_t align;
};
static struct allocation *allocations;
static struct notifier_block *notifier;
static int alloc_count, fail_alloc, fail_string, fail_resource, writes, last_magic, errors;

void *devm_kzalloc(struct device *dev, size_t size, int flags)
{
 struct allocation *a;
 (void)dev; (void)flags;
 if (++alloc_count == fail_alloc) return NULL;
 a = malloc(sizeof(*a)); assert(a);
 a->ptr = calloc(1, size); assert(a->ptr);
 a->next = allocations; allocations = a;
 return a->ptr;
}
void devm_kfree(struct device *dev, void *ptr)
{
 struct allocation **p = &allocations;
 (void)dev;
 while (*p && (*p)->ptr != ptr) p = &(*p)->next;
 assert(*p);
 struct allocation *a = *p; *p = a->next; free(a->ptr); free(a);
}
const char *kstrdup_const(const char *s, int flags)
{
 (void)flags;
 if (fail_string) return NULL;
 char *p = malloc(strlen(s) + 1); assert(p); strcpy(p, s); return p;
}
void kfree_const(const void *p) { free((void *)p); }
void host_dev_err(struct device *d, const char *fmt, ...)
{ (void)d; (void)fmt; errors++; }
int register_reboot_notifier(struct notifier_block *n)
{ assert(!notifier); notifier = n; return 0; }
int unregister_reboot_notifier(struct notifier_block *n)
{ assert(notifier == n); notifier = NULL; return 0; }
void *__devres_alloc_node(void (*fn)(struct device *, void *), size_t size, int flags)
{
 (void)flags;
 if (fail_resource) return NULL;
 struct resource *r = calloc(1, sizeof(*r) + size); assert(r);
 r->release = fn; return r + 1;
}
void devres_free(void *p) { free((struct resource *)p - 1); }
void devres_add(struct device *d, void *p)
{
 struct resource *r = (struct resource *)p - 1;
 r->next = d->resources; d->resources = r;
}
int devres_release(struct device *d, void (*fn)(struct device *, void *),
                   int (*match)(struct device *, void *, void *), void *data)
{
 struct resource **p = (struct resource **)&d->resources;
 while (*p) {
  struct resource *r = *p;
  if (r->release == fn && match(d, r + 1, data)) {
   *p = r->next; fn(d, r + 1); free(r); return 0;
  }
  p = &r->next;
 }
 return -ENOENT;
}
static int write_mode(struct reboot_mode_driver *r, unsigned int magic)
{ (void)r; writes++; last_magic = magic; return 0; }
static void clean_allocations(void)
{
 while (allocations) devm_kfree(NULL, allocations->ptr);
 fail_alloc = fail_string = fail_resource = alloc_count = writes = last_magic = errors = 0;
 assert(!notifier);
}
static struct property recovery = {"mode-recovery", 7, true, NULL};
static struct property normal = {"mode-normal", 3, true, &recovery};
static struct property bad = {"mode-bad", 0, false, &normal};
static struct property other = {"unrelated", 0, true, &bad};
static struct device_node node = {&other};

static void test_modes(void)
{
 struct device dev = {&node, NULL};
 struct reboot_mode_driver r = {.dev = &dev, .write = write_mode};
 assert(reboot_mode_register(&r) == 0 && notifier);
 assert(errors == 1);
 assert(notifier->notifier_call(notifier, 0, NULL) == NOTIFY_DONE);
 assert(writes == 1 && last_magic == 3);
 notifier->notifier_call(notifier, 0, "recovery");
 assert(writes == 2 && last_magic == 7);
 notifier->notifier_call(notifier, 0, "unknown"); assert(writes == 2);
 assert(reboot_mode_unregister(&r) == 0);
 clean_allocations();
}
static void test_failures(void)
{
 struct device dev = {&node, NULL};
 struct reboot_mode_driver r = {.dev = &dev, .write = write_mode};
 fail_alloc = 1;
 /* The invalid property is skipped before the first valid allocation. */
 assert(reboot_mode_register(&r) == -ENOMEM && !notifier);
 clean_allocations();
 fail_string = 1;
 assert(reboot_mode_register(&r) == -ENOMEM && !notifier);
 clean_allocations();
 struct property empty = {"mode-", 1, true, NULL};
 struct device_node empty_node = {&empty};
 dev.of_node = &empty_node;
 assert(reboot_mode_register(&r) == -EINVAL && !notifier);
 clean_allocations();
}
static void test_managed(void)
{
 struct device dev = {&node, NULL};
 struct reboot_mode_driver r = {.dev = &dev, .write = write_mode};
 assert(devm_reboot_mode_register(&dev, &r) == 0 && notifier && dev.resources);
 devm_reboot_mode_unregister(&dev, &r);
 assert(!notifier && !dev.resources);
 clean_allocations();
 fail_resource = 1;
 assert(devm_reboot_mode_register(&dev, &r) == -ENOMEM && !notifier);
 clean_allocations();
 fail_alloc = 1;
 assert(devm_reboot_mode_register(&dev, &r) == -ENOMEM && !dev.resources);
 clean_allocations();
}
int main(void)
{
 test_modes(); test_failures(); test_managed();
 puts("reboot_mode: 9 host scenarios passed");
 return 0;
}
