// SPDX-License-Identifier: GPL-2.0-only
// Host-side control-flow harness for extracted AW9620x source functions.
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef int32_t int32_t_alias;
#define AW_OK 0
#define AW_ERR 1
#define AW_ERR_CHIPID 2
#define AW_ERR_IRQ_INIT 3
#define AW_ERR_OLD_BOOT 5
#define AW_FALSE 0
#define AW96203CSR_CHIP_ID 0x20226203u
#define AW96205DNR_CHIP_ID 0x20226205u
#define AW96208CSR_CHIP_ID 0x20226208u
#define AW_NVR_CHIP_ID_ADDR 0x4190
#define AGREEMENT_UPDATE_FW 0
#define REG_UPDATE_FW 1
#define AWLOGE(...) ((void)0)
#define AWLOGD(...) ((void)0)

struct work_struct { int unused; };
struct aw9620x {
    int init_err_flag, arr_update_flag, update_fw_mode;
    struct { struct work_struct work; } update_work;
    void *dev;
};
#define container_of(ptr, type, member) ((type *)((char *)(ptr) - offsetof(type, member)))

static int aw_lock, locked;
static char trace[64], fail_event;
static unsigned int length, chip_id;
static int irq_result;
static void event(char c) {
    if (length + 1 >= sizeof(trace)) abort();
    trace[length++] = c;
    trace[length] = 0;
}
static int result(char c) { event(c); return fail_event == c ? -1 : 0; }
static void mutex_lock(int *lock) { (void)lock; if (locked++) abort(); }
static void mutex_unlock(int *lock) { (void)lock; if (--locked) abort(); }
static int aw9620x_reg_read_all_val(struct aw9620x *d, uint32_t *id, uint16_t addr) {
    (void)d;
    if (addr != AW_NVR_CHIP_ID_ADDR) abort();
    *id = chip_id;
    return result('N');
}
static int aw9620x_reg_update_boot_work(struct aw9620x *d) { (void)d; return result('B'); }
static int aw9620x_load_frimware_work(struct aw9620x *d) {
    return result(d->update_fw_mode == REG_UPDATE_FW ? 'f' : 'F');
}
static int aw9620x_recover_fun(struct aw9620x *d, int initial) {
    (void)d; if (initial) abort(); return result('R');
}
static int aw9620x_soft_reset(struct aw9620x *d) { (void)d; return result('S'); }
static int aw9620x_read_chipid(struct aw9620x *d) { (void)d; return result('C'); }
static int aw9620x_read_init_over_irq(struct aw9620x *d) { (void)d; event('I'); return irq_result; }
static int aw9620x_get_err_info(struct aw9620x *d) { (void)d; return result('E'); }
static void aw9620x_para_loaded(struct aw9620x *d) { (void)d; event('P'); }
static int aw9620x_load_def_reg_bin(struct aw9620x *d) { (void)d; return result('D'); }

#include "candidate_flow.inc"

struct scenario {
    int flag, array, irq;
    unsigned int id;
    char fail;
    const char *expected;
};
int main(void) {
    static const struct scenario cases[] = {
        {0,0,0,0,0,"FD"}, {0,1,0,0,0,""},
        {2,0,0,0,0,"FD"}, {2,1,0,0x20226203,0,"NBSCIFP"},
        {2,1,0,0x20226205,0,"NBSCIFP"}, {2,1,0,0x20226208,0,"NBSCIFP"},
        {2,1,0,0,0,"N"}, {2,1,0,0x20226203,'N',"N"},
        {2,1,-3,0x20226203,0,"NBSCIEFP"}, {2,1,-1,0x20226203,0,"NBSCI"},
        {3,1,0,0,0,"FP"}, {3,0,0,0,0,"FD"},
        {5,1,0,0,0,"BfRSCIP"}, {5,0,0,0,0,"BfRSCID"},
        {5,1,0,0,'B',"B"}, {5,1,0,0,'f',"Bf"},
        {5,1,0,0,'R',"BfR"}, {5,1,0,0,'S',"BfRS"},
        {5,1,0,0,'C',"BfRSC"}, {5,1,-3,0,0,"BfRSCI"},
        {3,1,0,0,'F',"FBfRSCIP"}, {3,0,0,0,'F',"FBfRSCID"},
        {4,0,0,0,0,""}, {6,1,0,0,0,""},
    };
    unsigned int n = sizeof(cases) / sizeof(cases[0]);
    for (unsigned int i = 0; i < n; i++) {
        struct aw9620x d = {0};
        d.init_err_flag = cases[i].flag;
        d.arr_update_flag = cases[i].array;
        chip_id = cases[i].id; fail_event = cases[i].fail; irq_result = cases[i].irq;
        length = 0; trace[0] = 0;
        aw9620x_update_work(&d.update_work.work);
        if (locked || strcmp(trace, cases[i].expected)) {
            fprintf(stderr, "case %u: got %s expected %s\n", i, trace, cases[i].expected);
            return 1;
        }
    }
    printf("%u\n", n);
    return 0;
}
