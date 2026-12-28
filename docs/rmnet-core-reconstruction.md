# rmnet_core · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](rmnet-core-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** O módulo implementa a camada de rede RMNET, incluindo configuração, agregação de pacotes e controle de fluxo. Os 443 símbolos de função coincidem, incluindo duas funções locais com o mesmo nome. Os 156 CRCs de importação, 140 exportações, dependências e seções e relocações verificadas coincidem com o original. As 11 entradas da tabela de bugs coincidem sem considerar números de linha. Doze verificações simuladas de classificação de pacotes passaram. A assinatura PKCS#7 local Coding-BR foi verificada.

O cabeçalho QMI da variante original foi necessário para reproduzir a estrutura de transação. A ordem dos objetos e as opções IPA3 e LA foram inferidas e conferidas na comparação. O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e a comunicação com o modem seguem sem teste. Nada foi instalado ou gravado no aparelho.

## English

**Offline comparison passed.** This module implements RMNET networking, including configuration, packet aggregation and flow control. All 443 function symbols match, including two local functions sharing a name. The 156 import CRCs, 140 exports, dependencies, and checked sections and relocations match the original. All 11 bug-table entries match with source lines ignored. Twelve simulated packet classification checks passed. The local Coding-BR PKCS#7 signature was verified.

The QMI header from the matching variant was needed to reproduce the transaction structure. Object order and IPA3 and LA options were inferred and checked against the compiled module. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and modem communication remain untested. Nothing was installed or written to the device.

[Fontes / Sources](../references/nx809j-rmnet-core/SOURCE.md) · [Código / Code](../drivers/rmnet_core/) · [Auditoria / Audit](../validation/rmnet-core-candidate.json) · [Todos os símbolos / All symbols](../validation/rmnet-core-all-function-symbols.json) · [Seções / Sections](../validation/rmnet-core-runtime-comparison.json) · [Tabela de bugs / Bug table](../validation/rmnet-core-bug-comparison.json) · [Certificado / Certificate](../certificates/coding-br-rmnet-core.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/rmnet_core.ko PROVIDERS=/path/original/modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_rmnet_core.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, os quatro módulos provedores originais, Python com pyelftools e compilador C local. O script gera um candidato sem assinatura.

Requires Android Clang 19 r536225, ARM64 kernel build files, the four original provider modules, Python with pyelftools, and a host C compiler. The script produces an unsigned candidate.
