/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef NX809J_ZLOG_COMMON_PROTECTED_H
#define NX809J_ZLOG_COMMON_PROTECTED_H
#include "zlog_common.h"

/*
 * The protected provider synchronizes notify callbacks before unregister
 * returns. Callers must unregister before freeing their callback code.
 * Unregister must never be called from a zlog notify callback.
 */
struct zlog_client *zlog_register_client_protected(struct zlog_mod_info *module);
#endif
