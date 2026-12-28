# msm_geni_serial · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Comparação offline aprovada com ABI em revisão.** Coincidem 89/89 funções, 136/136 CRCs de importação, dependências e seções verificadas. A assinatura PKCS#7 local Coding-BR foi verificada. Passaram 6 verificações simuladas de transmissão UART.

A origem dos símbolos de `qcom_ipc_logging` foi inferida a partir da dependência do módulo original. A ABI do provedor segue em revisão. A aceitação pelo kernel e o funcionamento físico seguem sem teste. O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed with ABI under review.** All 89/89 functions, 136/136 import CRCs, dependencies and checked sections match. The local Coding-BR PKCS#7 signature was verified. Six simulated UART transmit checks passed.

The `qcom_ipc_logging` symbol ownership was inferred from the stock module dependency. Its provider ABI remains under review. Kernel acceptance and hardware behavior remain untested. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-msm-geni-serial/SOURCE.md) · [Código / Code](../drivers/msm-geni-serial/) · [Auditoria / Audit](../validation/msm-geni-serial-candidate.json) · [Funções / Functions](../validation/msm-geni-serial-functions.json) · [Seções / Sections](../validation/msm-geni-serial-runtime.json) · [Certificado / Certificate](../certificates/coding-br-msm-geni-serial.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/msm_geni_serial.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_msm_geni_serial.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.
