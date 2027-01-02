# PDR de áudio / Audio PDR

Fontes locais fixadas em [sources.json](sources.json). A origem e licença dos arquivos upstream estão em [Coding-BR q6 PDR](../coding-br-q6-pdr/SOURCE.md). O C local acrescenta metadados Coding-BR. O Makefile é a receita Kbuild local. Os CRCs do kernel vêm dos objetos indicados em [kernel-providers.json](kernel-providers.json). Os três símbolos PDR vêm de uma compilação da fonte de pdr_interface. A cadeia Remoteproc permanece parcial. Nenhum teste no aparelho foi realizado nesta etapa.

Pinned local sources are listed in [sources.json](sources.json). Upstream origins and license are in [Coding-BR q6 PDR](../coding-br-q6-pdr/SOURCE.md). The local C adds Coding-BR metadata. The Makefile is the local Kbuild recipe. Kernel CRCs come from the objects in [kernel-providers.json](kernel-providers.json). The three PDR symbols come from a build of pdr_interface source. The Remoteproc chain remains partial. No device test was performed in this step.

O cabeçalho do kernel usado pelo candidato é `include/linux/soc/qcom/pdr.h` no snapshot local do kernel 6.12.23, SHA-256 `81566f9a172520aae215f4cadedb8cee538e3b0f152f88ae418449a1411765e2`. O modo `--prepared-kernel` usa a configuração NX809J fixada e recompila os objetos de provedores auditados. A comparação de controle está em [prepared-kernel-comparison.json](../../validation/prepared-kernel-comparison.json).

The candidate uses the local 6.12.23 kernel snapshot header `include/linux/soc/qcom/pdr.h`, SHA-256 `81566f9a172520aae215f4cadedb8cee538e3b0f152f88ae418449a1411765e2`. The prepared-kernel mode uses the pinned NX809J configuration and rebuilds each audited provider object. The control comparison is recorded in [prepared-kernel-comparison.json](../../validation/prepared-kernel-comparison.json).
