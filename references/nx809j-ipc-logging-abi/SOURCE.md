# IPC logging ABI · Fontes / Sources

A [implementação OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/kernel/trace/ipc_logging.c) foi consultada para as definições exportadas. O nome `mod_name` na definição de `ipc_log_context_create` é relevante para reproduzir o CRC. [URL e hash](sources.json).

A [sondagem local](../../drivers/rmnet-ctl/tests/ipc_logging_abi_probe.c) reproduziu os três CRCs IPC de `rmnet_ctl` e os dois usados por `msm_geni_serial`. [Resultados](../../validation/ipc-logging-abi-probe.json). A atribuição ao provedor `qcom_ipc_logging` continua inferida pelas dependências. Nunca carregue a sondagem.

The [OnePlus SM8850 implementation](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/kernel/trace/ipc_logging.c) was consulted for the exported definitions. The `mod_name` parameter name in `ipc_log_context_create` matters to CRC reproduction. [URL and hash](sources.json).

The [local probe](../../drivers/rmnet-ctl/tests/ipc_logging_abi_probe.c) reproduced three IPC CRCs in `rmnet_ctl` and two used by `msm_geni_serial`. [Results](../../validation/ipc-logging-abi-probe.json). Ownership by `qcom_ipc_logging` remains inferred from dependencies. Never load the probe.
