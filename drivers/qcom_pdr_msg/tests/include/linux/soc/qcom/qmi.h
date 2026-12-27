/* SPDX-License-Identifier: GPL-2.0 */
#ifndef NX809J_TEST_QMI_H
#define NX809J_TEST_QMI_H
#include <stdint.h>
#include <stddef.h>
typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;
/* Host definitions follow Linux v6.12.23 include/linux/soc/qcom/qmi.h. */
enum qmi_elem_type {
    QMI_EOTI, QMI_OPT_FLAG, QMI_DATA_LEN, QMI_UNSIGNED_1_BYTE,
    QMI_UNSIGNED_2_BYTE, QMI_UNSIGNED_4_BYTE, QMI_UNSIGNED_8_BYTE,
    QMI_SIGNED_2_BYTE_ENUM, QMI_SIGNED_4_BYTE_ENUM, QMI_STRUCT, QMI_STRING
};
enum qmi_array_type { NO_ARRAY, STATIC_ARRAY, VAR_LEN_ARRAY };
struct qmi_elem_info {
    enum qmi_elem_type data_type;
    u32 elem_len, elem_size;
    enum qmi_array_type array_type;
    u8 tlv_type;
    u32 offset;
    const struct qmi_elem_info *ei_array;
};
struct qmi_response_type_v01 { u16 result, error; };
extern const struct qmi_elem_info qmi_response_type_v01_ei[];
#endif
