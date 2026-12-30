# wcd_usbss_i2c · Preparação do ensaio / Trial preparation

## Português

**Candidata assinada localmente. Instalação ainda não autorizada.** O módulo original está ativo e vinculado ao dispositivo I²C `3-000e`. A leitura do aparelho confirmou o hash do arquivo, o Build ID, o slot `_a`, o boot e SELinux enforcing. [Estado original](../validation/wcd-usbss-i2c-device-baseline.json).

A candidata passou em duas compilações idênticas. Os 69 CRCs de importação e os 12 de exportação do original coincidem. Os 31 prefixos KCFI compartilhados coincidem. A candidata acrescenta a importação `regulator_bulk_disable`. O runtime normalizado difere do original.

A comparação da inicialização foi ampliada para 132 casos simulados. Em 72 casos os resultados observados coincidiram. Nas falhas de recursos e de registro do mux, a candidata faz limpeza adicional. Na simulação de primeira sondagem com contexto global nulo, o original apresentou 48 falhas de memória e a candidata nenhuma. Isso descreve o modelo simulado e não comprova uma falha no aparelho.

As imagens locais passaram na verificação de assinatura, hashtree, 319 caminhos com metadados iguais e 23 descritores AVB inalterados. Somente o arquivo do módulo alvo teve seu conteúdo alterado. A recuperação corresponde ao par atualmente lido no aparelho.

Antes de qualquer gravação, é necessária autorização específica. No TWRP, conferir slot, hashes e acesso aos arquivos de recuperação. O teste poderá afetar USB-C, áudio, carregamento e retomada. Gravar somente `vendor_dlkm_a` e `vbmeta_a`. Se o boot, o vínculo ou as funções falharem, restaurar o par anterior. Se a recuperação não estiver acessível no TWRP, interromper antes de gravar. Os testes físicos de USB, áudio, carregamento, suspensão e concorrência permanecem pendentes.

## English

**Candidate signed locally. Installation requires specific authorization.** The stock module is live and bound to I²C device `3-000e`. Read-only collection confirmed its file hash, Build ID, slot `_a`, boot and enforcing SELinux. [Baseline](../validation/wcd-usbss-i2c-device-baseline.json).

Two clean builds were identical. All 69 stock import CRCs, 12 export CRCs and 31 shared KCFI prefixes match. The candidate adds `regulator_bulk_disable`. Normalized runtime differs.

The probe comparison covers 132 simulated cases. Observed outcomes matched in 72. Resource and mux registration failures use additional candidate cleanup. With a null global context in the simulated first probe, stock produced 48 memory faults and the candidate produced none. This finding applies to the model and does not establish a device failure.

Local images passed signature and hashtree checks, with unchanged metadata for 319 paths and 23 unchanged AVB descriptors. Only the target module content changed. Recovery matches the pair currently read from the device.

A specific authorization is required before writing. In TWRP, verify the slot, hashes and access to recovery files. USB-C, audio, charging and resume may be affected. Write only `vendor_dlkm_a` and `vbmeta_a`. Restore the previous pair if boot, binding or functionality fails. Stop before writing if recovery is inaccessible in TWRP. Physical behavior and concurrency remain unverified.

## Evidências / Evidence

[Revisão](wcd-usbss-i2c-review.md) · [Assinatura](../validation/wcd-usbss-i2c-signed-trial.json) · [Imagens](../validation/wcd-usbss-i2c-image-preflight.json) · [Inicialização](../validation/wcd-usbss-i2c-next-probe-lifecycle.json) · [CRCs](../validation/wcd-usbss-i2c-next-versions.json) · [KCFI](../validation/wcd-usbss-i2c-next-kcfi.json) · [Runtime](../validation/wcd-usbss-i2c-next-runtime.json) · [Reprodução](../validation/wcd-usbss-i2c-reproducibility.json) · [Preparação](../tools/prepare_wcd_usbss_trial_image.py) · [Gravação](../tools/write_wcd_usbss_trial.sh) · [Restauração](../tools/restore_wcd_usbss_trial.sh) · [Leitura](../tools/probe_wcd_usbss_device.py)
