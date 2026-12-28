# Candidatas Qualcomm e periféricos

[Português](#português) · [English](#english)

## Português

| Módulo | Funções | CRCs de importação | Exportações | Estado |
|---|---:|---:|---:|---|
| `adsp_sleepmon` | 34/34 | 71/71 | 1 | CRC do tipo SMEM conferido, provedor inferido |
| `gh_irq_lend` | 15/15 | 21/21 | 10 | ABI pendente |
| `gh_rm_booster` | 9/9 | 30/30 | 0 | ABI pendente |
| `memlat` | 51/51 | 60/60 | 0 | ABI pendente |
| `gh_ctrl` | 18/18 | 18/18 | 1 | Correspondência offline |
| `msm_performance` | 23/23 | 53/53 | 1 | ABI pendente |
| `thermal_pause` | 13/13 | 34/34 | 3 | ABI pendente |
| `coresight-stm` | 29/29 | 54/54 | 0 | Correspondência offline |
| `coresight-qmi` | 10/10 | 23/23 | 4 | Correspondência offline |
| `mem-hooks` | 28/28 | 32/32 | 0 | Correspondência offline |
| `coresight-dummy` | 9/9 | 29/29 | 0 | Correspondência offline |
| `coresight-uetm` | 42/42 | 24/24 | 0 | ABI pendente |
| `f_fs_ipc_log` | 46/46 | 21/21 | 0 | ABI pendente |
| `glink_pkt` | 30/30 | 98/98 | 0 | ABI pendente |
| `leds-qcom-flash` | 16/16 | 26/26 | 1 | Correspondência offline |
| `mpam_msc_slc` | 16/16 | 31/31 | 0 | ABI pendente |
| `nb7vpq904m` | 33/33 | 39/39 | 0 | Correspondência offline |
| `qsee_ipc_irq_bridge` | 10/10 | 37/37 | 0 | ABI pendente |
| `spi-msm-geni` | 49/49 | 107/107 | 0 | ABI pendente |

As comparações cobrem código, seções de execução, relocações, exportações e metadados. Duas compilações limpas de cada candidata produziram arquivos idênticos. Para os provedores locais, os CRCs foram conferidos nos módulos originais. Os provedores ausentes foram inferidos a partir das dependências e dos símbolos e mantêm revisão de ABI pendente.

O CoreSight QMI usa o cabeçalho QMI da árvore de origem. O cabeçalho local contém um campo adicional na estrutura de transação. O CRC dos provedores locais foi conferido. Em mem-hooks, a opção `CONFIG_CMA_BEST_FIT` reproduziu o código original.

O provedor de gh_irq_lend também foi inferido. Os provedores de gh_rm_booster e memlat foram inferidos. Seus CRCs não foram conferidos em binários de provedores locais.

Em msm_performance, as opções de escalonamento e PMU reproduziram o código original. Os provedores qcom-pmu-lib e sched-walt permanecem inferidos.

Em thermal_pause, os dois registros de pausa e retomada usam nível informativo, conforme as mensagens do módulo original. O provedor sched-walt permanece inferido.

O CoreSight STM foi compilado com `__DISABLE_TRACE_MMIO__`, conforme a [alteração no Linux](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=798f589092770f5c584f4a6829fc10e595856239).

No SPI, os valores de timeout foram ajustados de 6000 para 1500 ms e de 6000 para 250 no deslocamento. Os valores foram identificados nas instruções do módulo original. As substituições constam do manifesto e são verificadas antes da compilação.

O prefixo de `vermagic` difere. Nenhuma candidata foi assinada ou instalada. A aceitação pelo kernel e o funcionamento físico continuam sem teste.

[Fontes e hashes](../references/nx809j-offline-qcom-batch/sources.json) · [Código](../drivers/offline_qcom_batch/)

Para repetir, defina `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `PROVIDER_DIR` e `OUT`. Execute `python3 tools/build_qcom_batch.py NOME` com uma saída nova.

| Módulo | Auditoria |
|---|---|
| `coresight-qmi` | [JSON](../validation/coresight-qmi-candidate.json) · [2 builds](../validation/coresight-qmi-reproducibility.json) |
| `mem-hooks` | [JSON](../validation/mem-hooks-candidate.json) · [2 builds](../validation/mem-hooks-reproducibility.json) |
| `coresight-stm` | [JSON](../validation/coresight-stm-candidate.json) · [2 builds](../validation/coresight-stm-reproducibility.json) |
| `thermal_pause` | [JSON](../validation/thermal-pause-candidate.json) · [2 builds](../validation/thermal-pause-reproducibility.json) |
| `msm_performance` | [JSON](../validation/msm-performance-candidate.json) · [2 builds](../validation/msm-performance-reproducibility.json) |
| `gh_ctrl` | [JSON](../validation/gh-ctrl-candidate.json) · [2 builds](../validation/gh-ctrl-reproducibility.json) |
| `gh_rm_booster` | [JSON](../validation/gh-rm-booster-candidate.json) · [2 builds](../validation/gh-rm-booster-reproducibility.json) |
| `memlat` | [JSON](../validation/memlat-candidate.json) · [2 builds](../validation/memlat-reproducibility.json) |
| `gh_irq_lend` | [JSON](../validation/gh-irq-lend-candidate.json) · [2 builds](../validation/gh-irq-lend-reproducibility.json) |
| `adsp_sleepmon` | [JSON](../validation/adsp-sleepmon-candidate.json) · [2 builds](../validation/adsp-sleepmon-reproducibility.json) · [SMEM](../validation/adsp-sleepmon-smem-review.json) |
| `coresight-dummy` | [JSON](../validation/coresight-dummy-candidate.json) · [2 builds](../validation/coresight-dummy-reproducibility.json) |
| `coresight-uetm` | [JSON](../validation/coresight-uetm-candidate.json) · [2 builds](../validation/coresight-uetm-reproducibility.json) |
| `f_fs_ipc_log` | [JSON](../validation/f-fs-ipc-log-candidate.json) · [2 builds](../validation/f-fs-ipc-log-reproducibility.json) |
| `glink_pkt` | [JSON](../validation/glink-pkt-candidate.json) · [2 builds](../validation/glink-pkt-reproducibility.json) |
| `leds-qcom-flash` | [JSON](../validation/leds-qcom-flash-candidate.json) · [2 builds](../validation/leds-qcom-flash-reproducibility.json) |
| `mpam_msc_slc` | [JSON](../validation/mpam-msc-slc-candidate.json) · [2 builds](../validation/mpam-msc-slc-reproducibility.json) |
| `nb7vpq904m` | [JSON](../validation/nb7vpq904m-candidate.json) · [2 builds](../validation/nb7vpq904m-reproducibility.json) |
| `qsee_ipc_irq_bridge` | [JSON](../validation/qsee-ipc-irq-bridge-candidate.json) · [2 builds](../validation/qsee-ipc-irq-bridge-reproducibility.json) |
| `spi-msm-geni` | [JSON](../validation/spi-msm-geni-candidate.json) · [2 builds](../validation/spi-msm-geni-reproducibility.json) |

## English

| Module | Functions | Import CRCs | Exports | Status |
|---|---:|---:|---:|---|
| `adsp_sleepmon` | 34/34 | 71/71 | 1 | SMEM type CRC checked, provider inferred |
| `gh_irq_lend` | 15/15 | 21/21 | 10 | ABI review |
| `gh_rm_booster` | 9/9 | 30/30 | 0 | ABI review |
| `memlat` | 51/51 | 60/60 | 0 | ABI review |
| `gh_ctrl` | 18/18 | 18/18 | 1 | Offline match |
| `msm_performance` | 23/23 | 53/53 | 1 | ABI review |
| `thermal_pause` | 13/13 | 34/34 | 3 | ABI review |
| `coresight-stm` | 29/29 | 54/54 | 0 | Offline match |
| `coresight-qmi` | 10/10 | 23/23 | 4 | Offline match |
| `mem-hooks` | 28/28 | 32/32 | 0 | Offline match |
| `coresight-dummy` | 9/9 | 29/29 | 0 | Offline match |
| `coresight-uetm` | 42/42 | 24/24 | 0 | ABI review |
| `f_fs_ipc_log` | 46/46 | 21/21 | 0 | ABI review |
| `glink_pkt` | 30/30 | 98/98 | 0 | ABI review |
| `leds-qcom-flash` | 16/16 | 26/26 | 1 | Offline match |
| `mpam_msc_slc` | 16/16 | 31/31 | 0 | ABI review |
| `nb7vpq904m` | 33/33 | 39/39 | 0 | Offline match |
| `qsee_ipc_irq_bridge` | 10/10 | 37/37 | 0 | ABI review |
| `spi-msm-geni` | 49/49 | 107/107 | 0 | ABI review |

The comparisons cover code, runtime sections, relocations, exports and metadata. Two clean builds of each candidate produced identical files. Original local provider CRCs were checked. Missing providers were inferred from dependencies and symbols and remain under ABI review.

CoreSight QMI uses the source tree QMI header. The local header contains an additional transaction structure field. Local provider CRCs were checked. For mem-hooks, `CONFIG_CMA_BEST_FIT` reproduced the original code.

The provider for gh_irq_lend was also inferred. The providers for gh_rm_booster and memlat were inferred. Their CRCs could not be checked against local provider binaries.

For msm_performance, scheduler and PMU options reproduced the original code. The qcom-pmu-lib and sched-walt providers remain inferred.

In thermal_pause, the pause and resume messages use the info level to match the original module. The sched-walt provider remains inferred.

CoreSight STM was built with `__DISABLE_TRACE_MMIO__`, following the [Linux change](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=798f589092770f5c584f4a6829fc10e595856239).

For SPI, the timeout values were changed from 6000 to 1500 ms and from 6000 to 250 for the offset. The values were identified in the original module instructions. The manifest records the replacements and verifies them before building.

The `vermagic` prefix differs. No candidate was signed or installed. Kernel acceptance and physical behavior remain untested.

[Sources and hashes](../references/nx809j-offline-qcom-batch/sources.json) · [Code](../drivers/offline_qcom_batch/)

To repeat, set `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `PROVIDER_DIR` and `OUT`. Run `python3 tools/build_qcom_batch.py NAME` with a new output directory.

| Module | Audit |
|---|---|
| `coresight-qmi` | [JSON](../validation/coresight-qmi-candidate.json) · [2 builds](../validation/coresight-qmi-reproducibility.json) |
| `mem-hooks` | [JSON](../validation/mem-hooks-candidate.json) · [2 builds](../validation/mem-hooks-reproducibility.json) |
| `coresight-stm` | [JSON](../validation/coresight-stm-candidate.json) · [2 builds](../validation/coresight-stm-reproducibility.json) |
| `thermal_pause` | [JSON](../validation/thermal-pause-candidate.json) · [2 builds](../validation/thermal-pause-reproducibility.json) |
| `msm_performance` | [JSON](../validation/msm-performance-candidate.json) · [2 builds](../validation/msm-performance-reproducibility.json) |
| `gh_ctrl` | [JSON](../validation/gh-ctrl-candidate.json) · [2 builds](../validation/gh-ctrl-reproducibility.json) |
| `gh_rm_booster` | [JSON](../validation/gh-rm-booster-candidate.json) · [2 builds](../validation/gh-rm-booster-reproducibility.json) |
| `memlat` | [JSON](../validation/memlat-candidate.json) · [2 builds](../validation/memlat-reproducibility.json) |
| `gh_irq_lend` | [JSON](../validation/gh-irq-lend-candidate.json) · [2 builds](../validation/gh-irq-lend-reproducibility.json) |
| `adsp_sleepmon` | [JSON](../validation/adsp-sleepmon-candidate.json) · [2 builds](../validation/adsp-sleepmon-reproducibility.json) · [SMEM](../validation/adsp-sleepmon-smem-review.json) |
| `coresight-dummy` | [JSON](../validation/coresight-dummy-candidate.json) · [2 builds](../validation/coresight-dummy-reproducibility.json) |
| `coresight-uetm` | [JSON](../validation/coresight-uetm-candidate.json) · [2 builds](../validation/coresight-uetm-reproducibility.json) |
| `f_fs_ipc_log` | [JSON](../validation/f-fs-ipc-log-candidate.json) · [2 builds](../validation/f-fs-ipc-log-reproducibility.json) |
| `glink_pkt` | [JSON](../validation/glink-pkt-candidate.json) · [2 builds](../validation/glink-pkt-reproducibility.json) |
| `leds-qcom-flash` | [JSON](../validation/leds-qcom-flash-candidate.json) · [2 builds](../validation/leds-qcom-flash-reproducibility.json) |
| `mpam_msc_slc` | [JSON](../validation/mpam-msc-slc-candidate.json) · [2 builds](../validation/mpam-msc-slc-reproducibility.json) |
| `nb7vpq904m` | [JSON](../validation/nb7vpq904m-candidate.json) · [2 builds](../validation/nb7vpq904m-reproducibility.json) |
| `qsee_ipc_irq_bridge` | [JSON](../validation/qsee-ipc-irq-bridge-candidate.json) · [2 builds](../validation/qsee-ipc-irq-bridge-reproducibility.json) |
| `spi-msm-geni` | [JSON](../validation/spi-msm-geni-candidate.json) · [2 builds](../validation/spi-msm-geni-reproducibility.json) |
