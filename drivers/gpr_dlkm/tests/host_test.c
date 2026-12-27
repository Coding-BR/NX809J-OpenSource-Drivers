#include <assert.h>
#include <errno.h>
#include <stdio.h>
enum gpr_subsys_state { GPR_SUBSYS_DOWN, GPR_SUBSYS_UP, GPR_SUBSYS_LOADED };
struct gpr_q6 { int q6_state, modem_state; };
static struct gpr_q6 q6;
#define atomic_read(p) (*(p))
#define atomic_set(p, v) (*(p)=(v))
#define dev_dbg(...) ((void)0)
#include "functions.inc"
int main(void) {
    assert(gpr_get_q6_state()==GPR_SUBSYS_DOWN);
    assert(gpr_get_modem_state()==GPR_SUBSYS_DOWN);
    for (int i=0; i<3; ++i) {
        assert(gpr_set_q6_state(i)==0);
        assert(gpr_get_q6_state()==(enum gpr_subsys_state)i);
        gpr_set_modem_state(i);
        assert(gpr_get_modem_state()==(enum gpr_subsys_state)i);
    }
    assert(gpr_set_q6_state(-1)==-EINVAL);
    assert(gpr_set_q6_state(3)==-EINVAL);
    puts("PASS: 13 simulated GPR state checks");
    return 0;
}
