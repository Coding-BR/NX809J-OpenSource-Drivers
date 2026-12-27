#include <assert.h>
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
typedef uint8_t u8;
#define IRQ_TYPE_EDGE_RISING 1
#define IRQ_TYPE_EDGE_FALLING 2
#define IRQ_TYPE_EDGE_BOTH 3
#define IRQ_TYPE_LEVEL_HIGH 4
#define IRQ_TYPE_LEVEL_LOW 8
#define pr_err(...) ((void)0)
enum { IRQ_SET_TYPE, IRQ_POL_HIGH, IRQ_POL_LOW, IRQ_LATCHED_CLR, IRQ_EN_SET, IRQ_MAX_REGS };
struct i2c_pmic_periph { u8 cached[IRQ_MAX_REGS]; };
struct irq_data { unsigned long hwirq; struct i2c_pmic_periph *p; };
static struct i2c_pmic_periph *irq_data_get_irq_chip_data(struct irq_data *d) { return d->p; }
#include "functions.inc"
int main(void) {
    struct i2c_pmic_periph p = {0};
    struct irq_data d = {4, &p};
    assert(!i2c_pmic_irq_set_type(&d, IRQ_TYPE_EDGE_RISING));
    assert(p.cached[IRQ_SET_TYPE] == 4 && p.cached[IRQ_POL_HIGH] == 4 && !p.cached[IRQ_POL_LOW]);
    assert(!i2c_pmic_irq_set_type(&d, IRQ_TYPE_EDGE_FALLING));
    assert(p.cached[IRQ_SET_TYPE] == 4 && !p.cached[IRQ_POL_HIGH] && p.cached[IRQ_POL_LOW] == 4);
    assert(!i2c_pmic_irq_set_type(&d, IRQ_TYPE_EDGE_BOTH));
    assert(p.cached[IRQ_POL_HIGH] == 4 && p.cached[IRQ_POL_LOW] == 4);
    assert(!i2c_pmic_irq_set_type(&d, IRQ_TYPE_LEVEL_HIGH));
    assert(!p.cached[IRQ_SET_TYPE] && p.cached[IRQ_POL_HIGH] == 4 && !p.cached[IRQ_POL_LOW]);
    assert(!i2c_pmic_irq_set_type(&d, IRQ_TYPE_LEVEL_LOW));
    assert(!p.cached[IRQ_POL_HIGH] && p.cached[IRQ_POL_LOW] == 4);
    assert(i2c_pmic_irq_set_type(&d, 0) == -EINVAL);
    puts("PASS: 6 simulated PMIC interrupt type checks");
}
