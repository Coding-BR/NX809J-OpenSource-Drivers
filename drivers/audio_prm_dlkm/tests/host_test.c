#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#define HW_CORE_ID_LPASS 1
static struct { int lpi_pcm_logging_enable; unsigned int prm_sleep_api_supported; } g_prm;
static int calls, last_enable, last_core;
static int _audio_prm_set_lpass_cpu_lpr_req(uint8_t enable) {
    ++calls; last_enable=enable; return -101;
}
static int _audio_prm_set_lpass_hw_core_req(uint32_t core, uint8_t enable) {
    ++calls; last_core=core; last_enable=enable; return -202;
}
#include "functions.inc"
int main(void) {
    audio_prm_set_lpi_logging_status(1); assert(g_prm.lpi_pcm_logging_enable==1);
    audio_prm_set_lpi_logging_status(0); assert(g_prm.lpi_pcm_logging_enable==0);
    g_prm.prm_sleep_api_supported=1;
    assert(audio_prm_set_vote_against_sleep(1)==-101 && calls==1 && last_enable==1);
    assert(audio_prm_set_vote_against_sleep(0)==-101 && calls==2 && last_enable==0);
    g_prm.prm_sleep_api_supported=0;
    assert(audio_prm_set_vote_against_sleep(1)==-202 && calls==3 && last_enable==1);
    assert(audio_prm_set_vote_against_sleep(0)==-202 && calls==4 && last_core==HW_CORE_ID_LPASS);
    puts("PASS: 6 simulated audio PRM control checks");
    return 0;
}
