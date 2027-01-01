/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef ZTE_TPD_CFI_H
#define ZTE_TPD_CFI_H

/* arm64 CFI encodes the target register in the BRK immediate. */
static __always_inline void zte_tpd_cfi_fail_x8(const void *target, unsigned long type)
{
	register unsigned long target_reg asm("x8") = (unsigned long)target;
	register unsigned long type_reg asm("x17") = type;

	asm volatile("brk #0x8228" : : "r"(target_reg), "r"(type_reg) : "memory");
}

static __always_inline void zte_tpd_cfi_fail_x9(const void *target, unsigned long type)
{
	register unsigned long target_reg asm("x9") = (unsigned long)target;
	register unsigned long type_reg asm("x17") = type;

	asm volatile("brk #0x8229" : : "r"(target_reg), "r"(type_reg) : "memory");
}

#endif
