# sps_drv · validação offline / offline validation

## Português

O candidato SPS passou na comparação estrita. Os 131 corpos de função coincidiram em bytes. As seções normalizadas, dependências, 69 CRCs de kernel, três CRCs do provedor IPC e 35 exportações coincidiram.

Os arquivos C e cabeçalhos vêm da [base pública OnePlus SM8850](../references/nx809j-sps-drv-strict-sources/sources.json), revisão `d56830f69fa7cdda22716d65c8a7c89848938cf2`. O cabeçalho IPC vem da revisão fixada do projeto. O [Kbuild](../drivers/sps_drv/Makefile) segue a lista de componentes do arquivo `modules.bzl` da base. As opções SPS, NDP BAM, IPC e QCE optimized BAM foram selecionadas pela comparação offline com o ELF original. O resultado inicial sem a última opção divergia em funções BAM.

[Relatório](../validation/sps-drv-strict-upgrade-candidate.json) · [Fontes e provedores](../references/nx809j-sps-drv-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/sps-drv/)

A [rodada posterior](sps-drv-device-preflight.md) repetiu os builds, assinou uma cópia e preparou imagens locais. Não houve instalação ou teste funcional no aparelho. A operação do hardware permanece sem validação física.

## English

The SPS candidate passed strict offline comparison. All 131 function bodies, normalized sections, dependencies, 69 kernel CRCs, three IPC provider CRCs and 35 exports matched.

The C files and headers come from the pinned public OnePlus SM8850 tree. The IPC header comes from the pinned project revision. Kbuild follows the component list in the upstream `modules.bzl`. SPS, NDP BAM, IPC and QCE optimized BAM options were selected using offline ELF comparisons. The initial build without the last option differed in BAM functions.

The [later review](sps-drv-device-preflight.md) repeated the builds, signed a copy and prepared local images. No installation or functional device test occurred. Hardware operation remains unverified.
