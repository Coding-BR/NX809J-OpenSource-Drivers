#include <assert.h>
#include <stdio.h>
#include "constants.inc"
#include "functions.inc"
int main(void)
{
    assert(qmp_get_function_number(QMP_SDCA_NORMAL_PORT) == FUNC_NUM_SMP_MIC1);
    assert(qmp_get_function_number(QMP_SDCA_LP_PORT) == FUNC_NUM_SMP_MIC2);
    assert(qmp_get_function_number(-1) == FUNC_NUM_SMP_MIC1);
    assert(dai_id_to_port_id(QMP_DAI_NORMAL) == QMP_SDCA_NORMAL_PORT);
    assert(dai_id_to_port_id(QMP_DAI_LP) == QMP_SDCA_LP_PORT);
    assert(dai_id_to_port_id(-1) == QMP_SDCA_NORMAL_PORT);
    puts("PASS: 6 simulated QMP port mapping checks");
}
