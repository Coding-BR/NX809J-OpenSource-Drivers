/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef NX809J_ZTE_MISC_OWNED_H
#define NX809J_ZTE_MISC_OWNED_H

#include "../../../drivers/zte_misc/zte_misc.h"

struct module;

#define ZTE_CODING_BR_PROTECTED_VERSION "coding-br-protected-1"

/*
 * Sleepable APIs. The descriptor and arg identify one registration and must
 * remain valid until unregister returns. The caller must unregister before
 * freeing arg or completing owner teardown. Never unregister from a callback
 * using this registry's SRCU domain.
 */
int zte_misc_register_owned(const struct zte_misc_ops *ops, void *arg,
                            struct module *owner);
int zte_misc_unregister_owned(const struct zte_misc_ops *ops, void *arg,
                              struct module *owner);

#endif
