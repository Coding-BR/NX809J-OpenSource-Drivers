# wcd_usbss_i2c · Ensaio no aparelho / Device trial

## Português

**Candidata Coding-BR ativa no aparelho.** Após autorização, o TWRP confirmou os arquivos de recuperação por USB. Foram gravadas somente `vendor_dlkm_a` e `vbmeta_a`, com hashes conferidos. O Android iniciou com SELinux enforcing. O módulo, Build ID e vínculo I²C `3-000e` conferem. [Resultado](../validation/wcd-usbss-i2c-device-result.json) · [Execução](../validation/wcd-usbss-i2c-trial-execution.json) · [Estado anterior](../validation/wcd-usbss-i2c-device-baseline.json).

A candidata passou em duas compilações idênticas. Os 69 CRCs de importação e os 12 de exportação do original coincidem. Os 31 prefixos KCFI compartilhados coincidem. A candidata acrescenta a importação `regulator_bulk_disable`. O runtime normalizado difere do original.

A comparação da inicialização foi ampliada para 132 casos simulados. Em 72 casos os resultados observados coincidiram. Nas falhas de recursos e de registro do mux, a candidata faz limpeza adicional. Na simulação de primeira sondagem com contexto global nulo, o original apresentou 48 falhas de memória e a candidata nenhuma. Isso descreve o modelo simulado e não comprova uma falha no aparelho.

As imagens locais passaram na verificação de assinatura, hashtree, 319 caminhos com metadados iguais e 23 descritores AVB inalterados. Somente o arquivo do módulo alvo teve seu conteúdo alterado. A recuperação corresponde ao par atualmente lido no aparelho.

A leitura após o boot mostrou ADB por USB conectado, papel Type-C de dispositivo e alimentação USB online. A placa ALSA foi listada. O usuário confirmou áudio e carga funcionais. O modo de áudio e a velocidade de carga não foram medidos. Troca de papéis, suspensão e concorrência permanecem sem validação física. O par anterior permanece disponível para restauração pelo TWRP se alguma função falhar. [Interfaces](../validation/wcd-usbss-i2c-interface-snapshot.json).

## English

**Coding-BR candidate live on device.** After authorization, TWRP verified recovery files over USB. Only `vendor_dlkm_a` and `vbmeta_a` were written and their hashes checked. Android booted with enforcing SELinux. Module identity, Build ID and I²C binding `3-000e` matched. [Result](../validation/wcd-usbss-i2c-device-result.json) · [Execution](../validation/wcd-usbss-i2c-trial-execution.json) · [Baseline](../validation/wcd-usbss-i2c-device-baseline.json).

Two clean builds were identical. All 69 stock import CRCs, 12 export CRCs and 31 shared KCFI prefixes match. The candidate adds `regulator_bulk_disable`. Normalized runtime differs.

The probe comparison covers 132 simulated cases. Observed outcomes matched in 72. Resource and mux registration failures use additional candidate cleanup. With a null global context in the simulated first probe, stock produced 48 memory faults and the candidate produced none. This finding applies to the model and does not establish a device failure.

Local images passed signature and hashtree checks, with unchanged metadata for 319 paths and 23 unchanged AVB descriptors. Only the target module content changed. Recovery matches the pair currently read from the device.

After boot, USB ADB was connected, Type-C reported the device role and USB supply was online. The ALSA card was listed. The user confirmed audio and charging work. Audio routing and charging rate were not independently measured. Role changes, suspend and concurrency remain unverified. The previous pair remains available for TWRP restoration if a function fails. [Interfaces](../validation/wcd-usbss-i2c-interface-snapshot.json).

## Evidências / Evidence

[Revisão](wcd-usbss-i2c-review.md) · [Assinatura](../validation/wcd-usbss-i2c-signed-trial.json) · [Imagens](../validation/wcd-usbss-i2c-image-preflight.json) · [Inicialização](../validation/wcd-usbss-i2c-next-probe-lifecycle.json) · [CRCs](../validation/wcd-usbss-i2c-next-versions.json) · [KCFI](../validation/wcd-usbss-i2c-next-kcfi.json) · [Runtime](../validation/wcd-usbss-i2c-next-runtime.json) · [Reprodução](../validation/wcd-usbss-i2c-reproducibility.json) · [Preparação](../tools/prepare_wcd_usbss_trial_image.py) · [Gravação](../tools/write_wcd_usbss_trial.sh) · [Restauração](../tools/restore_wcd_usbss_trial.sh) · [Leitura](../tools/probe_wcd_usbss_device.py)

## Restauração posterior / Subsequent restoration

O par WCD foi restaurado durante a investigação do primeiro ensaio de `soc_fan`. O boot, a identidade e o vínculo foram conferidos antes da nova instalação de `soc_fan`. / The WCD pair was restored during the first fan trial and verified before the fan reinstall. [Resultado](../validation/wcd-usbss-i2c-restored-result.json).
