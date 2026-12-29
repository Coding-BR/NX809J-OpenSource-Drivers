# Gunyah e SCM · validação offline

| Módulo | Funções | CRCs de importação | CRCs de exportação |
|---|---:|---:|---:|
| [gh_arm_drv](../references/nx809j-boot-candidates/gh_arm_drv.json) | 7/7 | 10/10 | 5/5 |
| [gh_msgq](../references/nx809j-boot-candidates/gh_msgq.json) | 13/13 | 24/24 | 7/7 |
| [gh_rm_drv](../references/nx809j-boot-candidates/gh_rm_drv.json) | 129/129 | 85/85 | 67/67 |
| [qcom-scm](../references/nx809j-boot-candidates/qcom-scm.json) | 132/132 | 93/93 | 98/98 |

As quatro candidatas coincidiram também nas seções normalizadas e nos metadados comparados. Os CRCs de importação foram gerados das fontes do kernel e dos provedores de módulos registrados. Os relatórios identificam cada provedor.

A configuração de `gh_msgq` usa `CONFIG_QTVM_WITH_AVF=1`. A candidata `gh_rm_drv` usa os objetos `gh_rm_core` e `gh_rm_iface` e o cabeçalho SCM fixado no manifesto. Para `qcom-scm`, a ordem dos objetos e as opções de módulo e Gunyah constam no Makefile compartilhado com o diagnóstico anterior. A compilação diagnóstica antiga usava CRCs provisórios, preservada em [relatório histórico](../validation/boot-qcom-scm-diagnostic-candidate.json). A [validação atual](../validation/boot-qcom-scm-candidate.json) usa provedores compilados.

As candidatas [mem-prot](../validation/boot-mem-prot-candidate.json), [arm_smmu_pmu](../validation/boot-arm_smmu_pmu-candidate.json) e [gic_intr_routing](../validation/boot-gic_intr_routing-candidate.json) foram recompiladas com as exportações de SCM. Os módulos permanecem sem assinatura e sem teste no aparelho nesta rodada.

## English

The four candidates matched the listed functions, import and export CRCs, normalized sections and compared metadata offline. SCM imports now use source-built providers. Three dependent candidates were rebuilt with the source-built SCM exports. No device testing occurred.
