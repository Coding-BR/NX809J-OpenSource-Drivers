# spss_utils · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](spss-utils-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência de execução offline.** O módulo oferece interfaces de controle e eventos do subsistema de processador seguro SPSS. A fonte pública OnePlus SM8850 foi compilada localmente para ARM64.

- Coincidiram 16/16 funções, 52/52 CRCs importados e as dependências declaradas. O módulo não exporta símbolos.
- As opções `CONFIG_QCOM_SPSS_MODULE=1` e `CONFIG_QCOM_RPROC_COMMON_MODULE=1` reproduzem as chamadas aos provedores SPSS e de notificações presentes no original. Os CRCs foram conferidos com os módulos provedores originais.
- A comparação de seções e relocações passou. Passaram 12 verificações simuladas de eventos, incluindo sinalização, espera, interrupção e identificadores inválidos.
- A assinatura CMS local foi verificada. O BTF não foi gerado sem `vmlinux`. A aceitação pelo kernel, os dispositivos e o processamento seguro seguem sem teste.
- Nenhuma instalação ou gravação foi feita no aparelho.

[Fontes](../references/nx809j-spss-utils/SOURCE.md) · [Código](../drivers/spss-utils/) · [Auditoria](../validation/spss-utils-candidate.json) · [Funções](../validation/spss-utils-functions.json) · [CRCs](../validation/spss-utils-versions.json) · [Seções](../validation/spss-utils-runtime.json) · [Testes](../validation/spss-utils-host-test.txt) · [Certificado](../certificates/coding-br-spss-utils.pem)

## English

**Offline runtime match.** This module provides control and event interfaces for the SPSS secure processor subsystem. The public OnePlus SM8850 source was built locally for ARM64.

- All 16 functions, 52 import CRCs and declared dependencies match. The module exports no symbols.
- `CONFIG_QCOM_SPSS_MODULE=1` and `CONFIG_QCOM_RPROC_COMMON_MODULE=1` reproduce the stock SPSS and notifier provider calls. CRCs were checked against the original provider modules.
- Section and relocation comparison passed. 12 simulated event checks passed, including signaling, waiting, interruption and invalid identifiers.
- The local CMS signature was verified. BTF was unavailable without `vmlinux`. Kernel acceptance, devices and secure processing remain untested.
- No device installation or write occurred.

[Sources](../references/nx809j-spss-utils/SOURCE.md) · [Code](../drivers/spss-utils/) · [Audit](../validation/spss-utils-candidate.json) · [Functions](../validation/spss-utils-functions.json) · [CRCs](../validation/spss-utils-versions.json) · [Sections](../validation/spss-utils-runtime.json) · [Tests](../validation/spss-utils-host-test.txt) · [Certificate](../certificates/coding-br-spss-utils.pem)

## Reproduzir / Reproduce

```sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/spss_utils.ko PROVIDER_DIR=/path/stock-modules \
OUT=/tmp/spss-utils-review TEST_PYTHON=python3 bash tools/build_spss_utils.sh
```

Use uma pasta de saída nova sem espaços ou parênteses. O script produz uma candidata sem assinatura e relatórios locais. Requer LLVM, Python, pyelftools e kmod. / Use a new output directory without spaces or parentheses. The script produces an unsigned candidate and local reports. LLVM, Python, pyelftools and kmod are required.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-spss-utils-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
