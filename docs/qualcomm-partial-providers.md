# Provedores Qualcomm e candidatas dependentes

> **Atualização posterior / Later update.** [A compilação correta do escalonador recuperou os CRCs e atualizou esta cadeia](scheduler-kbuild-provider-recovery.md). As limitações descritas abaixo registram a investigação anterior. / The limitations below describe the earlier investigation.

## Atualização do regmap

O [qti-regmap-debugfs](../references/nx809j-boot-candidates/qti-regmap-debugfs.json) agora coincide em 13/13 funções, 37/37 CRCs de importação, 4/4 de exportação e seções normalizadas. O parâmetro `regmap_data_write` e sua condição de escrita foram inferidos do módulo original e registrados nas substituições do manifesto. A chamada a `add_taint` presente na fonte de referência foi removida na compilação para corresponder ao original. As candidatas [qcom-spmi-pmic](../validation/boot-qcom-spmi-pmic-candidate.json) e [qcom-i2c-pmic](../validation/vendor-qcom-i2c-pmic-candidate.json) foram recompiladas com as exportações dessa fonte. Sem teste no aparelho.

The regmap candidate now matches 13/13 functions, 37/37 import CRCs, 4/4 export CRCs and normalized sections offline. The recorded source substitutions reproduce the observed write-control parameter and remove the upstream taint call. The two dependent candidates were rebuilt with its source-generated exports. No device testing occurred.

## Atualização do SCM

O [qcom-scm](../references/nx809j-boot-candidates/qcom-scm.json) agora coincide em 132/132 funções, 93/93 CRCs de importação e 98/98 de exportação, com seções normalizadas. A cadeia Gunyah foi compilada de fonte. As três dependentes diretas foram recompiladas com as exportações de SCM. [Resultados e fontes](gunyah-source-batch.md). Sem instalação.

## Resultados offline históricos

| Módulo | Funções iguais | CRCs de importação | CRCs de exportação | Estado |
|---|---:|---:|---:|---|
| [qcom-scm](../references/nx809j-partial-candidates/qcom-scm.json) | 95/132 | diagnóstico | 98/98 | Parcial |
| [qti-regmap-debugfs](../references/nx809j-partial-candidates/qti-regmap-debugfs.json) | 11/13 | diagnóstico | 4/4 | Parcial |
| [arm_smmu_pmu](../references/nx809j-boot-candidates/arm_smmu_pmu.json) | 28/28 | 35/35 | 0 | Depende de SCM parcial |
| [mem-prot](../references/nx809j-boot-candidates/mem-prot.json) | 8/8 | 38/38 | 2/2 | Depende de SCM parcial |
| [gic_intr_routing](../references/nx809j-boot-candidates/gic_intr_routing.json) | 17/17 | 63/63 | 0 | Depende de SCM parcial |
| [qcom-spmi-pmic](../references/nx809j-boot-candidates/qcom-spmi-pmic.json) | 5/5 | 19/19 | 1/1 | Depende de regmap parcial |

As quatro candidatas dependentes também coincidem nas seções normalizadas. Os CRCs das exportações dos provedores foram gerados de suas fontes pelo Kbuild e comparados com os originais. A igualdade desses CRCs confirma a representação de tipos usada no cálculo, com as limitações do método. Ela não estabelece equivalência da implementação dos provedores. Os builds diagnósticos dos provedores usam CRCs originais provisórios nas importações. Nenhuma candidata foi assinada, carregada ou testada no aparelho nesta rodada.

O SCM apresenta 37 funções com bytes diferentes e a comparação normalizada falha. No regmap, `regmap_data_read_file` e `regmap_data_write_file` diferem. Essas diferenças exigem investigação antes de considerar os provedores completos. Os manifestos registram as fontes fixadas por revisão, hashes e alterações de preparação. O regmap usa uma alteração de metadados de licença durante a compilação.

## Reprodução

Prepare o ambiente de compilação descrito nos manifestos e em [auditoria Kbuild](kbuild-crc-audit.md). Os scripts exigem `KERNEL_SOURCE`, `KERNEL_OUT`, `TEST_PYTHON`, `STOCK` e `OUT`. Use um diretório de saída novo para cada execução. Para os provedores, execute [SCM](../tools/build_partial_qcom_scm.sh) ou [regmap](../tools/build_partial_qti_regmap_debugfs.sh) com o módulo original correspondente em `STOCK`. Para as candidatas dependentes, use [build_boot_candidate.sh](../tools/build_boot_candidate.sh) com `VENDOR_BOOT` e `BOOT_MANIFEST` apontando para a coleta original.

Os relatórios completos estão em [SCM](../validation/boot-qcom-scm-diagnostic-candidate.json), [regmap](../validation/boot-qti-regmap-debugfs-diagnostic-candidate.json), [SMMU](../validation/boot-arm_smmu_pmu-candidate.json), [mem-prot](../validation/boot-mem-prot-candidate.json), [GIC](../validation/boot-gic_intr_routing-candidate.json) e [SPMI](../validation/boot-qcom-spmi-pmic-candidate.json).

## English

The SCM and regmap implementations remain partial. Their source-generated export CRCs match the stock modules. Four dependent candidates match function bytes, normalized runtime sections and import CRCs offline, with partial providers. Diagnostic builds use stock import CRC placeholders. All candidates remain unsigned, uninstalled and untested on hardware.

## IPC, AOSS e gerenciamento de energia

| Módulo | Funções iguais | CRCs de importação | CRCs de exportação | Estado |
|---|---:|---:|---:|---|
| [qcom_ipc_logging](../references/nx809j-boot-candidates/qcom_ipc_logging.json) | 31/31 | 49/49 | 20/20 | Depende de minidump parcial |
| [qcom_aoss](../references/nx809j-boot-candidates/qcom_aoss.json) | 34/34 | 74/74 | 3/3 | Depende de IPC |
| [mem-offline](../references/nx809j-boot-candidates/mem-offline.json) | 21/21 | 46/46 | 0 | Depende de AOSS |
| [qcom_fdcvs](../references/nx809j-boot-candidates/qcom_fdcvs.json) | 8/8 | 18/18 | 0 | Depende de AOSS |
| [qcom_stats](../references/nx809j-partial-candidates/qcom_stats.json) | 27/34 | diagnóstico | 11/11 | Parcial |
| [sys_pm_vx](../references/nx809j-boot-candidates/sys_pm_vx.json) | 22/22 | 42/42 | 2/2 | Depende de AOSS e stats parcial |

As candidatas dependentes coincidem também nas seções normalizadas. A cadeia de estados acompanha as dependências transitivas. O build de `qcom_aoss` requer `CONFIG_IPC_LOGGING=1`. Em `qcom_fdcvs`, o limite de perfil foi inferido da comparação de instruções e ajustado de 6 para 10 durante a compilação. A substituição exata está no manifesto. O build diagnóstico de `qcom_stats` usa CRCs provisórios nas importações. Suas funções e seções ainda apresentam diferenças. Nenhum módulo foi instalado.

O [script de diagnóstico de stats](../tools/build_partial_qcom_stats.sh) reproduz a comparação com `STOCK` apontando para o original. O [relatório](../validation/boot-qcom_stats-diagnostic-candidate.json) registra as diferenças. Os [CRCs do kernel](../validation/kbuild-crc-audit.json) são auditados em objetos Kbuild completos.

### English

IPC logging, AOSS, mem-offline, FDCVS and system power management match the offline comparisons with partial dependencies. The FDCVS profile limit was inferred from the stock instruction and recorded as a build-time source replacement. Stats remains partial. No modules were installed.
