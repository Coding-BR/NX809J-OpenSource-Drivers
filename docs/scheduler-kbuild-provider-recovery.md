# Recuperação dos CRCs do escalonador / Scheduler CRC recovery

## Português

O Kbuild inclui `kernel/sched/syscalls.c` em `kernel/sched/build_policy.c`. A compilação isolada de `syscalls.c` gerava CRCs diferentes dos originais. A compilação de `build_policy.o` gerou os valores exigidos pelo NX809J para `sched_set_normal` e `sched_setattr`.

Os manifestos registram o objeto compilado e a fonte incluída com seus hashes. O script verifica o hash e a inclusão antes de compilar. Os dois valores provisórios foram removidos. As candidatas abaixo foram recompiladas e comparadas com as exportações geradas de fonte. Os números de funções correspondem aos nomes únicos comparados em bytes brutos. As seções e relocações comparadas também coincidem após normalização.

| Módulo | Funções iguais | CRCs de importação | CRCs de exportação |
|---|---:|---:|---:|
| [deferred-free-helper](../validation/boot-deferred-free-helper-candidate.json) | 6 | 18 | 1 |
| [qcom_dma_heaps](../validation/boot-qcom_dma_heaps-candidate.json) | 81 | 114 | 21 |
| [minidump](../validation/boot-minidump-candidate.json) | 77 | 124 | 14 |
| [qcom_ipc_logging](../validation/boot-qcom_ipc_logging-candidate.json) | 31 | 49 | 20 |
| [qcom_aoss](../validation/boot-qcom_aoss-candidate.json) | 34 | 74 | 3 |
| [mem-offline](../validation/boot-mem-offline-candidate.json) | 21 | 46 | 0 |
| [qcom_fdcvs](../validation/boot-qcom_fdcvs-candidate.json) | 8 | 18 | 0 |
| [qcom_logbuf_boot_log](../validation/boot-qcom_logbuf_boot_log-candidate.json) | 4 | 17 | 0 |
| [qcom_logbuf_vendor_hooks](../validation/boot-qcom_logbuf_vendor_hooks-candidate.json) | 5 | 10 | 0 |
| [pmic-pon-log](../validation/boot-pmic-pon-log-candidate.json) | 5 | 16 | 0 |
| [qcom-pdc](../validation/boot-qcom-pdc-candidate.json) | 11 | 46 | 0 |
| [memory_dump_v2](../validation/boot-memory_dump_v2-candidate.json) | 22 | 43 | 3 |
| [crm-v2](../validation/boot-crm-v2-candidate.json) | 45 | 65 | 8 |
| [msm_qmp](../validation/boot-msm_qmp-candidate.json) | 28 | 58 | 0 |
| [qti_dynamic_hw_trip](../validation/vendor-qti_dynamic_hw_trip-candidate.json) | 6 | 16 | 0 |
| [qti-ocp-notifier](../validation/vendor-qti-ocp-notifier-candidate.json) | 8 | 23 | 0 |

A cadeia de `minidump` passa agora pela candidata completa de `qcom_dma_heaps`. O relatório de `sys_pm_vx` aponta `qcom_stats` como provedor parcial através de `clk-qcom`. Veja a [recuperação dos provedores de clocks](clk-qcom-stats-recovery.md). As comparações são locais e não demonstram equivalência funcional integral ou aceitação pelo kernel em execução. As candidatas desta rodada estão sem assinatura e não foram instaladas ou carregadas no smartphone.

A [auditoria Kbuild](../validation/kbuild-crc-audit.json) verifica os CRCs de kernel registrados nos objetos compilados. Para reproduzir, prepare o ambiente conforme [auditoria Kbuild](kbuild-crc-audit.md) e execute `tools/build_boot_candidate.sh NOME` com um novo `OUT`. Para as duas candidatas de vendor, use `CANDIDATE_SCOPE=vendor`.

## English

The scheduler's `build_policy.c` includes `syscalls.c`. Building the real Kbuild translation unit reproduces the stock scheduler CRCs. The two diagnostic stock CRC overrides were removed, and the affected chain was rebuilt. The remaining `sys_pm_vx` dependency on `qcom_stats` is partial. All comparisons are offline. No module was installed or loaded on the phone.
