/* SPDX-License-Identifier: GPL-2.0-only */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
struct qcom_pdm_data { int unused; };
struct qcom_pdm_domain_data {
    const char *domain;
    unsigned int instance_id;
    const char *services[];
};
static int calls, fail_at;
static const char *names[8];
static int qcom_pdm_add_service_domain(struct qcom_pdm_data *data,
        const char *service, const char *domain, unsigned int instance) {
    (void)data;
    assert(!strcmp(domain, "audio") && instance == 42);
    names[calls++] = service;
    return calls == fail_at ? -5 : 0;
}
#define TMS_SERVREG_SERVICE "tms/servreg"
#include "functions.inc"
int main(void) {
    struct qcom_pdm_data data = {0};
    struct qcom_pdm_domain_data *d = calloc(1, sizeof(*d) + 3 * sizeof(d->services[0]));
    assert(d);
    d->domain = "audio"; d->instance_id = 42;
    d->services[0] = "svc1"; d->services[1] = "svc2";
    assert(qcom_pdm_add_domain(&data, d) == 0 && calls == 3);
    assert(!strcmp(names[0], "tms/servreg") && !strcmp(names[1], "svc1")
           && !strcmp(names[2], "svc2"));
    for (fail_at = 1; fail_at <= 3; fail_at++) {
        calls = 0;
        assert(qcom_pdm_add_domain(&data, d) == -5 && calls == fail_at);
    }
    calls = 0; fail_at = 0; d->services[0] = NULL;
    assert(qcom_pdm_add_domain(&data, d) == 0 && calls == 1);
    free(d);
    puts("PASS: 5 simulated protection-domain registration checks");
    return 0;
}
