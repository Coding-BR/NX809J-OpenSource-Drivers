#include <assert.h>
#include <stdbool.h>
#include <stdio.h>
#define NO_SERVICE -2
#define AUDIO_NOTIFIER_ADSP_DOMAIN 0
#define AUDIO_NOTIFIER_MODEM_DOMAIN 1
#define AUDIO_NOTIFIER_MAX_DOMAINS 2
#define AUDIO_NOTIFIER_SSR_SERVICE 0
#define AUDIO_NOTIFIER_PDR_SERVICE 1
static struct { int state; } service_data[2][2];
#include "functions.inc"
int main(void) {
    assert(audio_notifier_get_default_service(0)==AUDIO_NOTIFIER_PDR_SERVICE);
    assert(audio_notifier_get_default_service(1)==AUDIO_NOTIFIER_SSR_SERVICE);
    assert(audio_notifier_get_default_service(2)==NO_SERVICE);
    service_data[0][0].state=service_data[0][1].state=NO_SERVICE;
    assert(!audio_notifier_is_service_enabled(0));
    service_data[0][0].state=0; assert(audio_notifier_is_service_enabled(0));
    service_data[0][0].state=NO_SERVICE; service_data[0][1].state=1;
    assert(audio_notifier_is_service_enabled(0));
    service_data[1][0].state=service_data[1][1].state=NO_SERVICE;
    assert(!audio_notifier_is_service_enabled(1));
    puts("PASS: 7 simulated audio notifier routing checks");
    return 0;
}
