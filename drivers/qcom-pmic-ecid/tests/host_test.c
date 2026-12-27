#include <stdint.h>
#include <stdio.h>
#include <assert.h>
#include <string.h>
#include <errno.h>
typedef uint8_t u8;
typedef uint32_t u32;
typedef uint64_t u64;
#define MAX_CHAR_SIZE 32
#define cpu_to_be64(v) ((unsigned long long)__builtin_bswap64(v))
#define cpu_to_be32(v) __builtin_bswap32(v)
struct pmic_ecid { char ecid_str[MAX_CHAR_SIZE]; };
#define scnprintf snprintf
#include "functions.inc"
int main(void) {
    union { uint64_t align; u8 bytes[16]; } input = {.bytes = {0,1,2,3,4,5,6,7,8,9,10,11}};
    struct pmic_ecid p = {0};
    assert(store_ecid_info(NULL,input.bytes) == -EINVAL);
    assert(store_ecid_info(&p,input.bytes) == 26);
    assert(!strcmp(p.ecid_str,"0x000102030405060708090a0b"));
    puts("PASS: 3 simulated PMIC ECID formatting checks");
}
