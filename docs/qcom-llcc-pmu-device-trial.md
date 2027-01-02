# qcom_llcc_pmu · Ensaio no NX809J / NX809J trial

## Português

Em 02/01/2027, a candidata Coding-BR iniciou no slot A com SELinux Enforcing. O Build ID ativo corresponde ao módulo assinado, o dispositivo `31095000.llcc-pmu` está vinculado, o evento `llcc-pmu` foi registrado e `qcom_pmu_lib` está ativo. O [LLCC](llcc-qcom-device-trial.md) anterior permaneceu ativo com o mesmo Build ID. Não houve marcadores de erro correspondentes no log consultado.

A candidata tem 15/15 corpos de função, 28/28 CRCs de importação, 1/1 exportação e 10/10 marcas KCFI coincidentes. Duas compilações independentes foram idênticas. As seções de runtime coincidiram após normalização de símbolos e relocações. Dados nomeados e BSS apresentam diferenças de ordenação nos relatórios. A simulação comparou 15 casos de consulta de tipo e aceitação de eventos.

Uma amostra breve pela interface perf registrou contagens não nulas para o evento de leitura `0x1000` enquanto o evento estava ativo. Foram observados 53.312 na CPU 0 e 16.312 na CPU 4, com tempo de execução igual ao tempo habilitado. A primeira tentativa, que leu após desabilitar o evento, retornou zero. As contagens variam com a carga e não constituem uma comparação de precisão com o original. Suspensão e retomada permanecem sem teste.

O [código de origem](offline-llcc-pmu-core-sources.md#qcom-llcc-pmu) vem da revisão fixada do LineageOS SM8850. O [plano de CRCs](../references/nx809j-qcom-llcc-pmu-source-abi/kernel-crc-plan.json) foi verificado por compilação de objetos do kernel. A assinatura CMS foi verificada localmente com o [certificado público](../certificates/coding-br-qcom-llcc-pmu.pem).

O TWRP verificou os backups e as imagens antes da gravação autorizada de `vendor_boot_a` e `vbmeta_a`. A leitura confirmou os hashes. O `vendor_dlkm_a` não mudou. Os backups anteriores permanecem no computador e foram conferidos no armazenamento temporário do TWRP. Não foi necessário restaurar.

## English

The signed candidate booted on slot A with SELinux Enforcing. Its Build ID, platform binding, registered event source and active consumer were verified. The previous LLCC candidate remained live. No matching kernel error markers were found.

All 15 function bodies, 28 import CRCs, one export and 10 KCFI tags matched. Two builds were identical. Normalized runtime sections matched, with named data and BSS ordering differences recorded. Fifteen ARM64 cases covered type lookup and event acceptance.

A short perf test sampled nonzero read counts on CPUs 0 and 4 while the event was enabled. An earlier read after disabling the event returned zero. Counts vary with workload and do not establish measurement accuracy. Suspend/resume remains untested.

TWRP verified the backups and wrote only the two authorized partitions. Readback matched. The previous pair is retained on the computer. No rollback was needed.

## Evidências / Evidence

- [Candidata](../validation/qcom-llcc-pmu-candidate-20270102.json) · [Resultado no aparelho](../validation/qcom-llcc-pmu-device-result-20270102.json) · [Comparações e amostras](../validation/qcom-llcc-pmu-preflight-20270102/)
- [Recompilação](../tools/rebuild_qcom_llcc_pmu_preflight.py) · [Plano de CRCs](../tools/prepare_qcom_llcc_pmu_crc_plan.py) · [Simulação](../tools/test_qcom_llcc_pmu_arm64.py)
- [Teste do contador](../tools/test_qcom_llcc_pmu_counter.c) · [Preparação AVB](../tools/prepare_qcom_llcc_pmu_boot_trial.py) · [Procedimento TWRP](../tools/qcom_llcc_pmu_boot_trial.sh) · [Sonda](../tools/probe_qcom_llcc_pmu_boot_trial.py)

Para recuperar, entre no TWRP, copie o par anterior verificado e o script para a mesma pasta e execute `sh trial.sh --authorized-pmu-restore` com autorização específica. Confira os hashes antes de reiniciar. O armazenamento temporário do TWRP pode ser perdido ao reiniciar. Preserve os backups externos.
