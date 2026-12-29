# ipanetm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](ipanetm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada com propriedade do logging observada.** O módulo inicia e encerra os componentes tardios WWAN e RNDIS do IPA. As duas funções, os oito CRCs de importação, as dependências e as seções e relocações verificadas coincidem com o original. O módulo não exporta símbolos. Passaram oito testes de host e 72 cenários ARM64 com provedores simulados. Duas compilações limpas coincidiram.

Os corpos das funções foram preservados. Um cabeçalho local descreve os dois campos de logging do contexto IPA nos deslocamentos 0x8568 e 0x8570. Os acessos foram conferidos nos binários originais de ipanetm e ipam. O provedor ipam teve os CRCs de seus símbolos importados conferidos. A leitura de kallsyms confirmou qcom_ipc_logging como proprietário de ipc_log_string. Os CRCs de importação concordam entre os consumidores originais consultados. O binário do provedor e a estrutura completa do contexto seguem em revisão.

O comportamento original retorna o resultado da inicialização RNDIS mesmo quando o registro WWAN falha. Na configuração isolada desta revisão, o vermagic e os metadados coincidem. O BTF não foi gerado por falta de vmlinux. A assinatura Coding-BR registrada na auditoria anterior pertence à candidata anterior. A candidata desta revisão não foi assinada. A aceitação pelo kernel e o funcionamento no aparelho seguem sem teste. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed with logging ownership observed.** The module starts and stops the late IPA WWAN and RNDIS components. Both functions, eight import CRCs, dependencies, and checked sections and relocations match the original. The module exports no symbols. Eight host tests and 72 ARM64 scenarios with mocked providers passed. Two clean builds matched.

Function bodies were preserved. A local header describes the two IPA context logging fields at offsets 0x8568 and 0x8570. Accesses were checked in the original ipanetm and ipam binaries. Imported ipam symbol CRCs were checked against its provider. Read-only kallsyms confirmed qcom_ipc_logging ownership of ipc_log_string. Stock consumers agree on the import CRC. The provider binary and complete context layout remain under review.

The original behavior returns the RNDIS initialization result even if WWAN registration fails. In the isolated configuration, vermagic and metadata match. BTF was not generated without vmlinux. The Coding-BR signature in the previous audit belongs to the earlier candidate. The candidate in this review was not signed. Kernel acceptance and device operation remain untested. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-ipanetm/SOURCE.md) · [Código / Code](../drivers/ipanetm/) · [Auditoria / Audit](../validation/ipanetm-candidate.json) · [Funções / Functions](../validation/ipanetm-function-comparison.json) · [Seções / Sections](../validation/ipanetm-runtime-comparison.json) · [Certificado / Certificate](../certificates/coding-br-ipanetm.pem)

[Nova revisão / New review](../validation/ipanetm-offline-review.json) · [ARM64](../validation/ipanetm-offline-arm64.json) · [CRCs](../validation/ipanetm-offline-versions.json) · [Runtime](../validation/ipanetm-offline-runtime.json) · [Metadados / Metadata](../validation/ipanetm-offline-metadata.json)

A candidata reproduzível desta revisão tem SHA-256 `36eb7700adb7c446742e21bd5d83413f5c093aa8b6642a648b329adcc243d3d1`. / The reproducible candidate in this review has this SHA-256.

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/ipanetm.ko PROVIDERS=/path/original/modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_ipanetm.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, o módulo original ipam, Python com pyelftools e Unicorn e compilador C local. O script gera um candidato sem assinatura.

Requires Android Clang 19 r536225, ARM64 kernel build files, the original ipam module, Python with pyelftools and Unicorn, and a host C compiler. The script produces an unsigned candidate.

[Propriedade observada / Observed ownership](../validation/qcom-ipc-logging-live-ownership.json) · [CRCs dos consumidores / Consumer CRCs](../validation/qcom-ipc-logging-consumers.json). Duas novas compilações reproduziram a candidata anterior sem assinatura. / Two new builds reproduced the previous unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-ipanetm-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
