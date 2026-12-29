# Provedores Qualcomm e candidatas dependentes

## Resultados offline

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
