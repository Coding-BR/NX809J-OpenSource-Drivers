# gsim · validação offline / offline validation

## Nova verificação / New verification

O [preparo do ensaio](gsim-device-preflight.md) registra duas compilações limpas, comparação normalizada, assinatura e sondagem somente de leitura. O módulo ainda não foi instalado.

The [trial preparation](gsim-device-preflight.md) records two clean builds, normalized comparison, signing and a read-only probe. The module has not been installed.

## Português

O módulo GSI passou na comparação estrita offline. Os 214 corpos de função coincidiram em bytes. As seções normalizadas, dependências, 76 CRCs de importação e 81 exportações também coincidiram.

Os componentes C e cabeçalhos GSI vieram da [árvore pública SM8850](../references/nx809j-gsim-strict-sources/sources.json). Os cabeçalhos IPC e minidump vieram da revisão fixada do projeto. Todos os arquivos têm hashes registrados. O [Kbuild](../drivers/gsim/Makefile) reproduz a ordem dos componentes do ELF original e usa o diretório local para a inclusão do cabeçalho de trace. A primeira ordem compilou as mesmas funções e produziu diferenças nas seções.

[Relatório](../validation/gsim-strict-upgrade-candidate.json) · [Fontes e provedores](../references/nx809j-gsim-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/gsim/)

O módulo não foi assinado, instalado ou testado no aparelho nesta rodada. A operação do hardware e a integração com a rede permanecem sem validação física.

## English

The GSI module passed strict offline comparison. All 214 function bodies matched in raw bytes. Normalized sections, dependencies, 76 import CRCs and 81 exports also matched.

GSI C files and headers came from the pinned public SM8850 tree. The IPC and minidump headers came from a pinned project revision. The local Kbuild reproduces the stock component order and locates the trace header locally. The first order preserved function bytes and changed section layout.

No signing, installation or device testing occurred in this round. Hardware operation and network integration remain unverified.
