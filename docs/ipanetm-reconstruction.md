# ipanetm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Comparação offline aprovada com revisão de ABI pendente.** O módulo inicia e encerra os componentes tardios WWAN e RNDIS do IPA. As duas funções, os oito CRCs de importação, as dependências e as seções e relocações verificadas coincidem com o original. O módulo não exporta símbolos. Oito cenários simulados passaram, incluindo falhas de registro e ausência dos buffers de logging. A assinatura PKCS#7 local Coding-BR foi verificada.

Os corpos das funções foram preservados. Um cabeçalho local descreve os dois campos de logging do contexto IPA nos deslocamentos 0x8568 e 0x8570. Os acessos foram conferidos nos binários originais de ipanetm e ipam. O provedor ipam teve os CRCs de seus símbolos importados conferidos. A propriedade de ipc_log_string foi inferida da dependência original qcom_ipc_logging. A estrutura completa do contexto e o provedor IPC seguem em revisão.

O comportamento original retorna o resultado da inicialização RNDIS mesmo quando o registro WWAN falha. O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e o funcionamento no aparelho seguem sem teste. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed with ABI review pending.** The module starts and stops the late IPA WWAN and RNDIS components. Both functions, eight import CRCs, dependencies, and checked sections and relocations match the original. The module exports no symbols. Eight simulated scenarios passed, including registration failures and missing logging buffers. The local Coding-BR PKCS#7 signature was verified.

Function bodies were preserved. A local header describes the two IPA context logging fields at offsets 0x8568 and 0x8570. Accesses were checked in the original ipanetm and ipam binaries. Imported ipam symbol CRCs were checked against its provider. Ownership of ipc_log_string was inferred from the original qcom_ipc_logging dependency. The complete context layout and IPC provider remain under review.

The original behavior returns the RNDIS initialization result even if WWAN registration fails. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and device operation remain untested. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-ipanetm/SOURCE.md) · [Código / Code](../drivers/ipanetm/) · [Auditoria / Audit](../validation/ipanetm-candidate.json) · [Funções / Functions](../validation/ipanetm-function-comparison.json) · [Seções / Sections](../validation/ipanetm-runtime-comparison.json) · [Certificado / Certificate](../certificates/coding-br-ipanetm.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/ipanetm.ko PROVIDERS=/path/original/modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_ipanetm.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, o módulo original ipam, Python com pyelftools e compilador C local. O script gera um candidato sem assinatura.

Requires Android Clang 19 r536225, ARM64 kernel build files, the original ipam module, Python with pyelftools and a host C compiler. The script produces an unsigned candidate.
