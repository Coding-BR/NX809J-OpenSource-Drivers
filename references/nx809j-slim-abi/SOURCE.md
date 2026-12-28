# SLIM ABI · Fontes / Sources

Os cabeçalhos público e privado vieram sem alterações do [kernel OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2). A [implementação de referência](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/slimbus/stream.c) usa os parâmetros `disconnect_ports` e `is_session_completed`. [URLs e hashes](sources.json).

A sondagem local compila três funções de tipos equivalentes e compara seus CRCs com as exportações do `slimbus.ko` original. O cabeçalho privado é necessário para descrever a estrutura completa do fluxo. O cabeçalho de logging é reutilizado de [rmnet_ctl](../../drivers/rmnet-ctl/include/linux/ipc_logging.h). A sondagem não implementa operações SLIM e nunca deve ser carregada.

The public and private headers came unchanged from the [OnePlus SM8850 kernel](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2). The [reference implementation](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/slimbus/stream.c) uses the parameters `disconnect_ports` and `is_session_completed`. [URLs and hashes](sources.json).

The local probe compiles three type-equivalent functions and compares their CRCs with exports from the original `slimbus.ko`. The private header is needed to describe the complete stream structure. The logging header is reused from [rmnet_ctl](../../drivers/rmnet-ctl/include/linux/ipc_logging.h). The probe implements no SLIM operations and must never be loaded.
