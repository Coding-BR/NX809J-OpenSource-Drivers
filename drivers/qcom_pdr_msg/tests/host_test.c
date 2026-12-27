/* SPDX-License-Identifier: GPL-2.0 */
#include <assert.h>
#include <stdio.h>
#include "pdr_internal.h"
const struct qmi_elem_info qmi_response_type_v01_ei[] = {{ .data_type = QMI_EOTI }};
static void check(const struct qmi_elem_info *e, size_t size) {
    unsigned int i = 0;
    for (; i < 64 && e[i].data_type != QMI_EOTI; i++) {
        assert(e[i].data_type > QMI_EOTI && e[i].data_type <= QMI_STRING);
        assert(e[i].elem_len && e[i].elem_size);
        assert(e[i].offset < size && e[i].elem_size <= size - e[i].offset);
        assert(e[i].array_type <= VAR_LEN_ARRAY);
        if (e[i].data_type == QMI_STRUCT) assert(e[i].ei_array);
    }
    assert(i > 0 && i < 64);
}
#define CHECK(name, type) check(name, sizeof(struct type))
int main(void) {
    CHECK(servreg_location_entry_ei, servreg_location_entry);
    CHECK(servreg_get_domain_list_req_ei, servreg_get_domain_list_req);
    CHECK(servreg_get_domain_list_resp_ei, servreg_get_domain_list_resp);
    CHECK(servreg_register_listener_req_ei, servreg_register_listener_req);
    CHECK(servreg_register_listener_resp_ei, servreg_register_listener_resp);
    CHECK(servreg_restart_pd_req_ei, servreg_restart_pd_req);
    CHECK(servreg_restart_pd_resp_ei, servreg_restart_pd_resp);
    CHECK(servreg_state_updated_ind_ei, servreg_state_updated_ind);
    CHECK(servreg_set_ack_req_ei, servreg_set_ack_req);
    CHECK(servreg_set_ack_resp_ei, servreg_set_ack_resp);
    CHECK(servreg_loc_pfr_req_ei, servreg_loc_pfr_req);
    CHECK(servreg_loc_pfr_resp_ei, servreg_loc_pfr_resp);
    puts("PASS: 12 simulated QMI schema checks");
    return 0;
}
