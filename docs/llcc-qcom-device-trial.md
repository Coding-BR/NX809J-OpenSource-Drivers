# llcc-qcom · Ensaio no NX809J / NX809J trial

## Português

**Boot e vínculo confirmados em 02/01/2027.** O módulo Coding-BR está no ramdisk de `vendor_boot`. O Android iniciou no slot A com SELinux Enforcing. O Build ID da candidata apareceu em execução, o controlador `31800000.cache-controller` está vinculado e os cinco consumidores `camera`, `msm_drm`, `msm_eva`, `msm_kgsl` e `msm_video` estão ativos. Não foram encontrados marcadores de erro de LLCC no log consultado. A coleta não mediu o funcionamento físico do cache nem a suspensão e retomada.

Duas compilações independentes produziram o mesmo hash. Os 17 corpos de função, 27 CRCs de importação, oito exportações e 14 marcas KCFI coincidem com o original. As seções de runtime coincidiram após normalização de símbolos e relocações. Os relatórios de dados nomeados, BSS e etiquetas de alocação mostram diferenças de organização e numeração de linhas. A correspondência normalizada de seções não prova equivalência física. Foram comparados 96 cenários ARM64 de acesso a descritores e erros iniciais. MMIO, bloqueios e inicialização real não foram simulados.

A origem dos três arquivos do driver é a revisão fixa do OnePlus SM8850, com hashes e licenças em [fontes](offline-llcc-pmu-core-sources.md#llcc-qcom). O Makefile é local. Os CRCs foram produzidos de objetos do kernel com a configuração do aparelho. A assinatura CMS do módulo foi verificada localmente com o certificado público [Coding-BR](../certificates/coding-br-llcc-qcom.pem). A aceitação de uma chave de assinatura pelo kernel não foi medida separadamente.

O ensaio autorizado preservou backups externos e verificou imagens, partições e hashes no TWRP. O TWRP estava acessível por USB, mas não conseguiu montar `/data`. Os arquivos de recuperação ficaram em `/tmp` durante o ensaio e os originais permanecem no computador. Foram gravadas apenas `vendor_boot_a` e `vbmeta_a`. A leitura posterior confirmou ambos os hashes. O hash de `vendor_dlkm_a` permaneceu igual. Não foi necessário restaurar.

## English

**Boot and binding verified on 2027-01-02.** The Coding-BR module resides in the vendor_boot ramdisk. Android booted on slot A with SELinux Enforcing. The candidate Build ID was live, the cache controller was bound, and all five consumers were active. No matching LLCC error markers appeared in the inspected log. Physical cache operation and suspend/resume remain unmeasured.

Two independent builds matched. All 17 function bodies, 27 import CRCs, eight exports and 14 KCFI tags matched. Runtime sections matched after symbol and relocation normalization. Named data, BSS and allocation tags have ordering or line-number differences recorded in the reports. The 96 ARM64 cases cover descriptor access and early errors. Hardware MMIO, locking and real probe behavior were not simulated.

The authorized TWRP trial verified the images, target partitions and hashes. USB recovery access worked, while mounting `/data` failed. Recovery files were staged in temporary storage and the originals remain on the computer. Only `vendor_boot_a` and `vbmeta_a` were written. Readback matched both hashes and `vendor_dlkm_a` remained unchanged. No rollback was needed.

## Evidências e recuperação / Evidence and recovery

- [Candidata](../validation/llcc-qcom-candidate-20270102.json) · [Comparações e imagens](../validation/llcc-qcom-preflight-20270102/) · [Resultado no aparelho](../validation/llcc-qcom-device-result-20270102.json)
- [Recompilação](../tools/rebuild_llcc_qcom_preflight.py) · [Simulação ARM64](../tools/test_llcc_qcom_arm64.py) · [Preparação AVB](../tools/prepare_llcc_qcom_boot_trial.py)
- [Procedimento TWRP](../tools/llcc_qcom_boot_trial.sh) · [Sonda de leitura](../tools/probe_llcc_qcom_boot_trial.py)

O procedimento TWRP exige autorização específica e verifica os hashes antes de gravar. Para restaurar, entre no TWRP, envie os dois backups verificados e o script para uma pasta temporária e execute `sh trial.sh --authorized-llcc-restore`. Confira os hashes antes de reiniciar. A restauração manual permite hashes desconhecidos após uma gravação interrompida, mantendo as verificações de alvo e dos backups. Se o USB falhar, a recuperação depende de acesso físico ao TWRP e de uma mídia legível. Preserve os backups externos.

The restore command requires the verified backup pair and the script in the same directory. After any interrupted write, remain in TWRP until both restored hashes match. The boot-module result is tracked separately from the 305-file vendor_dlkm dashboard.
