# Provedores reconstruídos · comparação offline / Rebuilt providers · offline comparison

[Nove provedores adicionais](provider-revalidation-2026-12-31.md) passaram na revisão estrita. Já estavam contados no inventário de 264/416. / Nine additional provider reviews passed offline. No installation.

**SPS · 264/416.** [sps_drv](sps-drv-source-abi.md) passou em 131/131 funções, 69 CRCs de kernel, três CRCs IPC e 35 exportações. Sem instalação. / No installation.

## Revisão de 31/12 / December 31 review

O [gsim](gsim-source-abi.md) passou em 214/214 funções, 76 CRCs de importação, 81 exportações e seções normalizadas. O inventário chegou a 263/416. [minidump](../validation/minidump-strict-upgrade-candidate.json) e [qcom_ipc_logging](../validation/qcom-ipc-logging-strict-upgrade-candidate.json) também receberam registros de provedores estritos já aprovados. Sem instalação.

The GSI candidate passed offline checks. The minidump and IPC logging records add evidence for previously matched providers. No device installation occurred.

O [radio-i2c-rtc6226-qca](radio-rtc6226-source-abi.md) passou em 53/53 funções e 78 CRCs de kernel, com seções normalizadas e dependências coincidentes. O inventário chegou a 262/416. Sem instalação ou teste físico.

The FM radio candidate passed 53/53 functions and 78 kernel CRCs with matching normalized sections and dependencies. The inventory reached 262/416. No device installation or physical test took place.

O [stub_dlkm](../validation/stub-dlkm-strict-upgrade-candidate.json) passou em 4/4 funções, seções normalizadas, dependências e 5 CRCs de kernel. A revisão reforça uma correspondência já contada no inventário de 261/416. O [drm_display_helper](drm-display-helper-source-review-2026-12-31.md) continua parcial após a compilação dos objetos. Sem instalação ou teste físico.

The stub module passed the strict offline checks. It was already counted in the 261/416 inventory. The display helper remains partial. No device installation or physical test took place.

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

## Continuação da comparação offline / Continued offline comparison

| Módulo | Funções | CRCs kernel + módulos | Evidências |
|---|---:|---:|---|
| smp2p | 19/19 | 56 + 4 | [Relatório](../validation/smp2p-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-smp2p-source-abi/evidence.json) |
| msm-mmrm | 51/51 | 42 + 2 | [Relatório](../validation/msm-mmrm-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-msm-mmrm-source-abi/evidence.json) |
| coresight-replicator | 19/19 | 48 + 6 | [Relatório](../validation/coresight-replicator-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-coresight-replicator-source-abi/evidence.json) |
| coresight-funnel | 22/22 | 53 + 6 | [Relatório](../validation/coresight-funnel-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-coresight-funnel-source-abi/evidence.json) |
| coresight-trace-noc | 19/19 | 18 + 6 | [Relatório](../validation/coresight-trace-noc-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-coresight-trace-noc-source-abi/evidence.json) |
| dcc_v2 | 47/47 | 50 + 1 | [Relatório](../validation/dcc-v2-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-dcc-v2-source-abi/evidence.json) |
| qcom_va_minidump | 15/15 | 46 + 2 | [Relatório](../validation/qcom-va-minidump-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-qcom-va-minidump-source-abi/evidence.json) |
| msm_sysstats | 13/13 | 47 + 1 | [Relatório](../validation/msm-sysstats-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-msm-sysstats-source-abi/evidence.json) |

Os sete resultados coincidiram nas seções normalizadas, dependências e exportações. As versões dos módulos foram geradas a partir das fontes. O MMRM coincidiu também nas sete exportações. Nenhuma candidata desta rodada foi assinada ou instalada. A operação física permanece sem verificação nesta rodada.

O `msm_sysstats` foi compilado com `CONFIG_MSM_SYSSTATS_STUB_NONEXPORTED_SYMBOLS=1`, como na revisão anterior. Essa opção zera as três métricas de swap e memória virtual no código. A correspondência dos bytes comparados não comprova que essas métricas estejam disponíveis no aparelho.

All seven matched normalized sections, dependencies and exports. Module versions were generated from source. All seven MMRM exports matched. No candidate in this round was signed or installed. Physical operation remains unverified in this round. The `msm_sysstats` build uses the previously documented stub configuration, which zeros three swap and virtual-memory metrics in the source.

### Comparações adicionais / Additional comparisons

| Módulo | Funções | CRCs kernel + módulos | Evidências |
|---|---:|---:|---|
| nb7vpq904m | 33/33 | 37 + 2 | [Relatório](../validation/nb7vpq904m-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-nb7vpq904m-source-abi/evidence.json) |
| memlat | 51/51 | 46 + 14 | [Relatório](../validation/memlat-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-memlat-source-abi/evidence.json) |
| redriver | 10/10 | 8 + 0 | [Relatório](../validation/redriver-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-redriver-source-abi/evidence.json) |
| clk-rpmh | 13/13 | 16 + 5 | [Relatório](../validation/clk-rpmh-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-clk-rpmh-source-abi/evidence.json) |
| kmparam | 13/13 | 6 + 0 | [Relatório](../validation/kmparam-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-kmparam-source-abi/evidence.json) |

O `clk-rpmh` usa a fonte OnePlus SM8850 fixada na revisão e o cabeçalho de bindings correspondente. As quatro substituições registradas no [esquema](../references/strict-legacy-build-specs.json) removem entradas adicionais ausentes da tabela de relocação do original. As 13 funções, as seções normalizadas e os CRCs coincidiram. O `kmparam` já constava na contagem e agora também tem uma compilação de provedor reproduzida.

The pinned OnePlus SM8850 clock source and matching binding header were used. Four recorded source substitutions remove entries absent from the stock relocation table. All 13 functions, normalized sections and CRCs matched. The already-counted `kmparam` now also has a reproducible provider build. No device installation or physical validation occurred.

**pm8941-pwrkey permanece parcial / remains partial.** A fonte comum compilou, mas coincidiu em 4/15 funções e omitiu 21 importações do original, incluindo elementos da política de pressão longa. A candidata adaptada anterior mantém sua limpeza de recursos e continua parcial. [Tentativa](../validation/pm8941-pwrkey-common-strict-attempt.json) · [Fonte](../references/nx809j-pm8941-pwrkey-strict/sources.json) · [Revisão anterior](../validation/pm8941-pwrkey-trial.json). No installation occurred.

### Armazenamento SDHCI / SDHCI storage

O `sdhci-msm` coincidiu em 79/79 funções, 140 CRCs do kernel e 15 CRCs de módulos, com seções normalizadas e dependências iguais. A fonte OnePlus SM8850 foi compilada com os cabeçalhos SDHCI do kernel fixado e os dois caminhos de inclusão ajustados no [esquema](../references/strict-legacy-build-specs.json). A configuração usa `CONFIG_IPC_LOGGING=1`. [Relatório](../validation/sdhci-msm-strict-upgrade-candidate.json) · [Fontes utilizadas](../references/nx809j-sdhci-msm-strict/sources.json) · [Fontes revisadas](../references/nx809j-sdhci-msm-strict/reviewed-sources.json). Sem instalação ou teste físico.

The `sdhci-msm` candidate matched 79/79 functions, 140 kernel CRCs and 15 module CRCs, normalized sections and dependencies. The build uses pinned SDHCI headers, two recorded include-path changes and `CONFIG_IPC_LOGGING=1`. No installation or physical testing occurred.

### I3C e IOMMU / I3C and IOMMU

| Módulo | Funções | CRCs kernel + módulos | Evidências |
|---|---:|---:|---|
| i3c-master-msm-geni | 74/74 | 123 + 11 | [Relatório](../validation/i3c-master-msm-geni-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-i3c-master-msm-geni-source-abi/evidence.json) |
| qcom_iommu_util | 110/110 | 122 + 1 | [Relatório](../validation/qcom-iommu-util-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-qcom-iommu-util-source-abi/evidence.json) |

As duas candidatas passaram na comparação offline de funções, versões, exportações, dependências e seções normalizadas. O inventário chegou a 229/416. As fontes e configurações são registradas nos relatórios. Não houve instalação, assinatura ou teste físico nesta rodada.

Both candidates passed offline comparisons of functions, versions, exports, dependencies and normalized sections. The inventory reached 229/416. No signing, installation or physical testing occurred.

### Tentativas parciais / Partial attempts

- [qcom_tsens](../validation/qcom-tsens-strict-attempt.json) · 46/51 funções brutas, 50/51 após normalização de chamadas internas. O modo térmico ainda difere.
- [i2c-msm-geni](../validation/i2c-msm-geni-strict-attempt.json) · 43/48 funções brutas, 46/48 após normalização. As rotinas de retomada e parada ainda diferem.
- [arm_smmu](../validation/arm-smmu-strict-attempt.json) · 161/184 funções brutas, 163/184 após normalização. Seções de execução também diferem.

As fontes alternativas revisadas estão no [registro de procedência](../references/nx809j-tsens-i2c-reviewed-sources.json).

Essas tentativas permanecem parciais e não entram na contagem. Nenhuma foi instalada. / These attempts remain partial and are excluded from the count. None was installed.

### Gunyah e sensores térmicos / Gunyah and thermal sensors

| Módulo | Funções | CRCs kernel + módulos | Evidências |
|---|---:|---:|---|
| gh_irq_lend | 15/15 | 8 + 13 | [Relatório](../validation/gh-irq-lend-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-gh-irq-lend-source-abi/evidence.json) |
| qcom_tsens | 51/51 | 56 + 2 | [Relatório](../validation/qcom-tsens-strict-upgrade-candidate.json) · [Adaptação](../references/nx809j-qcom-tsens-thermal-adaptation.md) · [Comparação por símbolos](../validation/strict-provider-upgrades/qcom-tsens/symbol-order-runtime.json) |

O `qcom_tsens` usa a fonte SM8850 com uma adaptação documentada do auxiliar
térmico. A função original e a referência SM8650 não fazem a chamada adicional
a `set_trips` nessa rotina. A comparação por símbolos verifica funções,
destinos de desvios, palavras de tipo, dados, strings, registros de desenrolamento
e relocações. A comparação bruta da ordem das seções continua divergente.
Os [testes negativos](../validation/symbol-order-comparator-negative-tests.json)
confirmaram a rejeição de alterações em cinco seções. O relatório parcial
anterior permanece como histórico. O inventário chegou a 231/416.

The thermal candidate uses the pinned SM8850 source with the documented helper
adaptation. The symbol-order comparison passed, while the original section-order
comparison remains different. Five controlled mutations were rejected.
Neither candidate was signed, installed or tested on hardware.

## I²C GENI · 48/48 funções offline

A revisão [OnePlus SM8850 cf87422](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/cf87422c8f0b932fe27ce6a00e6d5e6b5aad3440/drivers/i2c/busses/i2c-msm-geni.c)
coincidiu em 48/48 funções brutas, 99 CRCs do kernel e 5 de módulos.
As dependências e as seções de execução normalizadas coincidiram. A revisão
inclui a inicialização de erro na parada GSI e a correção de mapeamento DMA.
[Relatório](../validation/i2c-msm-geni-strict-upgrade-candidate.json) ·
[Comparações](../validation/strict-provider-upgrades/i2c-msm-geni/) ·
[Fontes](../references/nx809j-i2c-msm-geni-source-abi/evidence.json).

A comparação simulada adicional passou em 14 cenários de retomada e parada
fora do modo GSI, com conclusão bem-sucedida. Ela compara estado, escritas,
esperas e contagem de chamadas de log. Não cobre recuperação por timeout,
GSI, argumentos de log ou hardware físico.
[Resultados](../validation/i2c-msm-geni-bounded-emulation.json) ·
[Teste](../tools/test_i2c_msm_geni_emulation.py).

A tentativa SM8750 teve 24/48 funções normalizadas no objeto e falhou no
modpost por `sysfs_streq`. A variante Xiaomi SM8850 compilou, mas obteve
45/48 funções normalizadas. [Tentativa Xiaomi](../validation/i2c-msm-geni-xiaomi-attempt.json) ·
[Tentativa SM8750](../validation/i2c-msm-geni-sm8750-attempt.json).
Nenhuma candidata foi instalada ou assinada.

Para repetir a simulação, use Python com Unicorn e pyelftools.

```bash
python3 tools/test_i2c_msm_geni_emulation.py   --stock /caminho/original/i2c-msm-geni.ko   --candidate /caminho/candidata/i2c-msm-geni.ko
```

## Cinco comparações adicionais / Five additional comparisons

| Módulo | Funções brutas | CRCs do kernel + módulos | Evidências |
|---|---:|---:|---|
| coresight-tgu | 9/9 | 14 + 3 | [Relatório](../validation/coresight-tgu-strict-upgrade-candidate.json) |
| coresight-tpda | 29/29 | 28 + 6 | [Relatório](../validation/coresight-tpda-strict-upgrade-candidate.json) |
| qcom_cpuss_sleep_stats_v4 | 17/17 | 21 + 1 | [Relatório](../validation/qcom-cpuss-sleep-stats-v4-strict-upgrade-candidate.json) |
| qcom-vadc-common | 33/33 | 2 + 0 | [Relatório](../validation/qcom-vadc-common-strict-upgrade-candidate.json) |
| eud | 27/27 | 58 + 2 | [Relatório](../validation/eud-strict-upgrade-candidate.json) |

Os cinco já estavam no total offline. A comparação estrita reforça a evidência com provedores recompilados. Nenhum módulo foi instalado. / All five were already counted offline. Strict comparisons used rebuilt providers. No modules were installed.
