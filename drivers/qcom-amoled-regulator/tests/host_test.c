#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <assert.h>
typedef uint8_t u8;
#define fallthrough __attribute__((fallthrough))
struct ibb_regulator { u8 subtype, rev4; };
#include "constants.inc"
#include "functions.inc"
int main(void) {
    struct ibb_regulator b = {PM8350B_IBB, 1};
    assert(!is_spur_mitigation_supported(&b));
    b.rev4 = 2; assert(is_spur_mitigation_supported(&b));
    b.rev4 = 3; assert(is_spur_mitigation_supported(&b));
    b.subtype = PMD802X_IBB; assert(!is_spur_mitigation_supported(&b));
    b.subtype = PM8150A_IBB; assert(!is_spur_mitigation_supported(&b));
    b.subtype = 0; assert(!is_spur_mitigation_supported(&b));
    puts("PASS: 6 simulated AMOLED spur capability checks");
}
