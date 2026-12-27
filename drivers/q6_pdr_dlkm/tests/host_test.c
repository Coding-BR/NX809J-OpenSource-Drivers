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
static void *pdr_handle_alloc(void (*cb)(int,char *,void *),void *data) {
    (void)cb; (void)data; allocations++; return &handle;
}
static void *pdr_add_lookup(void *h,const char *name,const char *path) {
    assert(h==&handle && !strcmp(name,"avs/audio") && !strcmp(path,"msm/adsp/audio_pd"));
    lookups++; return &service;
}
static void pdr_handle_release(void *h) { assert(h==&handle); releases++; }
#include "functions.inc"
int main(void) {
    assert(audio_pdr_service_register(-1,NULL)==ERR_PTR(-EINVAL));
    assert(audio_pdr_service_register(1,NULL)==ERR_PTR(-EINVAL));
    assert(audio_pdr_service_register(0,NULL)==&service && allocations==1 && lookups==1);
    assert(audio_pdr_service_deregister(-1)==-EINVAL && releases==0);
    assert(audio_pdr_service_deregister(0)==0 && releases==1);
    puts("PASS: 5 simulated audio PDR checks");
    return 0;
}
