# Provedores reconstruídos · comparação offline / Rebuilt providers · offline comparison

Os resultados desta rodada usam CRCs de kernel e de módulos gerados das fontes fixadas. Os relatórios anteriores permanecem disponíveis como histórico. Nenhum módulo desta rodada foi instalado, assinado ou testado no aparelho.

These comparisons use kernel and module CRCs generated from pinned sources. Earlier reports remain available as history. No module in this round was signed, installed or tested on the phone.

| Módulo | Funções | CRCs kernel + módulo | Evidências |
|---|---:|---:|---|
| msm_gpi | 53/53 | 78 + 6 | [Relatório](../validation/msm-gpi-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-msm-gpi-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/msm-gpi/) |
| ufshcd-crypto-qti | 5/5 | 12 + 3 | [Relatório](../validation/ufshcd-crypto-qti-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-ufshcd-crypto-qti-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/ufshcd-crypto-qti/) |

As seções normalizadas, as dependências e as exportações coincidiram nos dois módulos. msm_gpi usa provedores IPC e SMEM com comparação estrita. UFS usa a cadeia ICE/SCM reconstruída. Os testes emulados de UFS cobriram 56 casos de callbacks e 64 de inicialização, sem diferenças observadas. Esses testes não verificam o hardware.

Both modules matched normalized sections, dependencies and exports. UFS emulation covered 56 callback and 64 initialization cases without observed differences. Hardware operation remains unverified.

## Reprodução / Reproduction

Prepare o ambiente conforme a [comparação em lote](offline-provider-batch.md). Use um cache novo e as referências indicadas nos relatórios. O índice dos resultados está em [strict-provider-upgrades](../validation/strict-provider-upgrades/index.json).

## Cadeia GLINK em análise / GLINK chain under review

A tentativa estrita de [qcom_glink](../validation/qcom-glink-strict-attempt.json) coincidiu em 49/50 funções e nos CRCs de importação e exportação. Uma adaptação local existente mantém uma diferença de código. As seções normalizadas ainda divergem. As candidatas de `qcom_glink_smem`, `rproc_qcom_common` e `qcom_sysmon` aguardam a validação do provedor. A [proveniência das fontes e do kernel](../references/glink-chain-source-provenance.json) fixa as entradas. Os arquivos em [registro](../tools/register_strict_glink_chain.py) preparam a tentativa e as fontes de referência estão em [GLINK](../references/nx809j-qcom-glink/sources.json), [GLINK SMEM](../references/nx809j-qcom-glink-smem/sources.json), [remoteproc](../references/nx809j-rproc-qcom-common/SOURCE.md) e [sysmon](../references/nx809j-qcom-sysmon/SOURCE.md).

The strict GLINK attempt matched 49/50 functions and import/export CRCs. An existing local adaptation leaves a code difference, and normalized sections still differ. Its three dependent candidates remain unverified. No device installation occurred.

## Rodada adicional · Additional batch

| Módulo | Funções | CRCs kernel + módulos | Exportações | Evidências |
|---|---:|---:|---:|---|
| debugcc-alor | 2/2 | 7 + 5 | 0 | [Relatório](../validation/debugcc-alor-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-debugcc-alor-source-abi/evidence.json) |
| gh_tlmm_vm_mem_access | 9/9 | 24 + 10 | 0 | [Relatório](../validation/gh-tlmm-vm-mem-access-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-gh-tlmm-vm-mem-access-source-abi/evidence.json) |
| qptf | 39/39 | 29 + 0 | 12 | [Relatório](../validation/qptf-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-qptf-source-abi/evidence.json) |
| bcl_pmic5 | 20/20 | 37 + 2 | 0 | [Relatório](../validation/bcl-pmic5-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-bcl-pmic5-source-abi/evidence.json) |
| qcom-spmi-adc5-gen3 | 26/26 | 49 + 7 | 3 | [Relatório](../validation/qcom-spmi-adc5-gen3-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-qcom-spmi-adc5-gen3-source-abi/evidence.json) |
| qti_power_telemetry | 22/22 | 45 + 5 | 0 | [Relatório](../validation/qti-power-telemetry-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-qti-power-telemetry-source-abi/evidence.json) |
| msm_geni_serial | 89/89 | 134 + 2 | 0 | [Relatório](../validation/msm-geni-serial-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-msm-geni-serial-source-abi/evidence.json) |

As sete candidatas coincidiram em funções, dependências, CRCs, exportações e seções normalizadas. As fontes de kernel estão fixadas na [proveniência](../references/strict-legacy-kernel-provenance.json). Os [esquemas de compilação](../references/strict-legacy-build-specs.json) e o [registrador](../tools/register_legacy_strict_batch.py) documentam as entradas. Nenhuma candidata desta rodada foi assinada, instalada ou testada no telefone.

All seven candidates matched the checked offline criteria. Physical operation remains unverified. No candidate was signed or installed in this batch.

**CoreSight dummy permanece parcial.** A adaptação local libera uma requisição e introduz `kfree`, ausente nas importações do original. O modpost falhou. A limpeza foi preservada enquanto a propriedade da memória não for esclarecida. [Tentativa](../validation/coresight-dummy-strict-attempt.json) · [Fontes](../references/nx809j-coresight-dummy/strict-sources.json).

CoreSight dummy remains partial. The local cleanup adds an import absent from stock, and modpost failed. Ownership needs review before changing cleanup.

**qti_ptd_share.** 8/8 funções, 10 CRCs do kernel e 14 CRCs de módulos coincidem, com dependências e seções normalizadas. Sem instalação. / No installation. [Relatório](../validation/qti-ptd-share-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-qti-ptd-share-source-abi/evidence.json).

**gh_panic_notifier.** 15/15 funções, 44 CRCs do kernel, 14 CRCs de módulos e 2 exportações. Sem instalação. / No installation. [Relatório](../validation/gh-panic-notifier-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-gh-panic-notifier-source-abi/evidence.json).

**dmesg_dumper.** 18/18 funções, 48 CRCs do kernel, 15 CRCs de módulos e 0 exportações. Sem instalação. / No installation. [Relatório](../validation/dmesg-dumper-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-dmesg-dumper-source-abi/evidence.json).

**BAM DMA permanece parcial.** [Tentativa](../validation/bam-dma-strict-attempt.json) compilou com CRCs de importação iguais, mas só 15/33 funções brutas coincidiram. A adaptação de gerenciamento de energia foi preservada. / The runtime power adaptation remains in place.

**zte_ir.** A [variante NX769J](../references/nx809j-zte-ir-nx769j/origin.json) coincidiu em 8/8 funções e 28 CRCs. A reconstrução anterior foi preservada. [Relatório](../validation/zte-ir-strict-upgrade-candidate.json). Sem instalação. / No installation.

**STM core permanece parcial.** [Tentativa](../validation/stm-core-local-strict-attempt.json) com 47/54 funções brutas. A proteção KCFI permanece habilitada. / KCFI remains enabled.

## Novas correspondências offline / New offline matches

| Módulo | Funções | CRCs kernel + módulos | Evidências |
|---|---:|---:|---|
| zte_ir | 8/8 | 28 + 0 | [Fonte e revisão](zte-ir-reconstruction.md) · [Relatório](../validation/zte-ir-strict-upgrade-candidate.json) |
| f_fs_ipc_log | 46/46 | 18 + 3 | [Relatório](../validation/f-fs-ipc-log-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-f-fs-ipc-log-source-abi/evidence.json) |
| gh_rm_booster | 9/9 | 27 + 3 | [Relatório](../validation/gh-rm-booster-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-gh-rm-booster-source-abi/evidence.json) |
| mpam_msc_slc | 16/16 | 26 + 5 | [Relatório](../validation/mpam-msc-slc-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-mpam-msc-slc-source-abi/evidence.json) |
| spi-msm-geni | 49/49 | 104 + 3 | [Relatório](../validation/spi-msm-geni-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-spi-msm-geni-source-abi/evidence.json) |

As seções normalizadas, dependências e exportações coincidiram. Os provedores de módulos foram recompilados a partir das fontes. Nenhum destes resultados comprova operação física. Nenhuma candidata desta rodada foi assinada ou instalada. / Normalized sections, dependencies and exports matched. Module providers were rebuilt from source. Hardware operation remains unverified.

**qsee_ipc_irq_bridge permanece pendente / remains pending.** A preparação da candidata depende de `rproc_qcom_common`, cuja cadeia ainda inclui o GLINK parcial. O lote não executou a compilação dessa candidata. / The batch did not build this candidate because the provider chain remains partial. [Fontes preparadas / Prepared sources](../references/nx809j-qsee-ipc-irq-bridge-source-abi/evidence.json) · [Cadeia GLINK / GLINK chain](../validation/qcom-glink-strict-attempt.json).
