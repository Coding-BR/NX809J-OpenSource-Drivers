// SPDX-License-Identifier: GPL-2.0-only
#include <assert.h>
#include <stdint.h>
#include <errno.h>
#include <stdio.h>
#include <string.h>
#define AUDIO_PDR_DOMAIN_MAX 1
#define SERVREG_NAME_LENGTH 64
#define ERR_PTR(e) ((void *)(intptr_t)(e))
#define pr_err(...) ((void)0)
struct audio_pdr_service {
    void *pdr_handle;
    char service_name[SERVREG_NAME_LENGTH+1], service_path[SERVREG_NAME_LENGTH+1];
};
static struct audio_pdr_service audio_pdr_services[]={{.service_name="avs/audio",.service_path="msm/adsp/audio_pd"}};
static int handle, service, allocations, lookups, releases;
static void *allocation_result, *lookup_result;
static void (*observed_callback)(int, char *, void *);
static void *observed_handle;

static void *pdr_handle_alloc(void (*cb)(int,char *,void *),void *data)
{
    assert(data == NULL);
    observed_callback = cb;
    allocations++;
    return allocation_result;
}

static void *pdr_add_lookup(void *h,const char *name,const char *path)
{
    assert(!strcmp(name,"avs/audio") && !strcmp(path,"msm/adsp/audio_pd"));
    observed_handle = h;
    lookups++;
    return lookup_result;
}

static void pdr_handle_release(void *h)
{
    observed_handle = h;
    releases++;
}

#include "functions.inc"

static void status_callback(int state, char *path, void *data)
{
    (void)state;
    (void)path;
    (void)data;
}

int main(void)
{
    allocation_result = &handle;
    lookup_result = &service;
    assert(audio_pdr_service_register(-1,NULL)==ERR_PTR(-EINVAL));
    assert(audio_pdr_service_register(1,NULL)==ERR_PTR(-EINVAL));
    assert(allocations==0 && lookups==0);
    assert(audio_pdr_service_register(0,status_callback)==&service);
    assert(allocations==1 && lookups==1 && observed_callback==status_callback);
    assert(observed_handle==&handle);
    assert(audio_pdr_service_deregister(-1)==-EINVAL && releases==0);
    assert(audio_pdr_service_deregister(1)==-EINVAL && releases==0);
    assert(audio_pdr_service_deregister(0)==0 && releases==1 && observed_handle==&handle);
    /* Exercise the wrapper's error return with a simulated provider. */
    allocation_result = ERR_PTR(-ENOMEM);
    lookup_result = ERR_PTR(-ENOMEM);
    assert(audio_pdr_service_register(0,NULL)==ERR_PTR(-ENOMEM));
    assert(allocations==2 && lookups==2 && observed_callback==NULL);
    assert(observed_handle==ERR_PTR(-ENOMEM));
    puts("PASS: simulated audio PDR checks");
    return 0;
}
