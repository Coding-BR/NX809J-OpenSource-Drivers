#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>
struct device { int id; };
struct snd_event_client { struct device *dev; void *ops; struct snd_event_client *next; };
static struct { struct snd_event_client *first; } snd_event_client_list;
#define list_for_each_entry(c,head,member) for ((c)=(head)->first; (c); (c)=(c)->next)
#include "functions.inc"
int main(void) {
    struct device a={1}, b={2}, c={3};
    struct snd_event_client second={.dev=&b,.ops=&b}, first={.dev=&a,.next=&second};
    assert(!find_snd_event_client(&a));
    snd_event_client_list.first=&first;
    assert(!find_snd_event_client(&a));
    assert(find_snd_event_client(&b)==&second);
    assert(!find_snd_event_client(&c));
    puts("PASS: 4 simulated sound event lookup checks");
    return 0;
}
