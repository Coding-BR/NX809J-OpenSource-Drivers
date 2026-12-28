# cpucp_log · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](cpucp-log-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada, com revisão de ABI pendente.** O módulo recebe registros de CPUCP e PDP por canais de mensagem e oferece controles de depuração. As 34 funções, 60 CRCs de importação, exportações, dependências e seções e relocações normalizadas coincidem com o original. Quatro verificações dos níveis de registro passaram no computador. A assinatura PKCS#7 local Coding-BR foi verificada.

A propriedade de `get_qcom_scmi_device` foi inferida como `qcom_scmi_client` pelos metadados originais. O binário do provedor segue indisponível para comparação direta. O prefixo de versão em vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e o funcionamento com firmware seguem sem teste. Nada foi instalado ou gravado no aparelho.

## English

**Offline comparison passed, with ABI review pending.** The module receives CPUCP and PDP logs over message channels and provides debugging controls. All 34 functions, 60 import CRCs, exports, dependencies, and normalized sections and relocations match the original. Four host log-level checks passed. The local Coding-BR PKCS#7 signature was verified.

Ownership of `get_qcom_scmi_device` was inferred as `qcom_scmi_client` from original metadata. The provider binary remains unavailable for direct comparison. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and firmware operation remain untested. Nothing was installed or written to the device.

[Fontes / Sources](../references/nx809j-cpucp-log/SOURCE.md) · [Código / Code](../drivers/cpucp_log/) · [Auditoria / Audit](../validation/cpucp-log-candidate.json) · [Funções / Functions](../validation/cpucp-log-function-comparison.json) · [Seções / Sections](../validation/cpucp-log-runtime-comparison.json) · [Certificado / Certificate](../certificates/coding-br-cpucp-log.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/cpucp_log.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_cpucp_log.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, Python com pyelftools e compilador C local. O script gera um candidato sem assinatura.

Requires Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools, and a host C compiler. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-cpucp-log-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
