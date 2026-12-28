# qcom_glink · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Comparação offline aprovada com revisão de ABI pendente.** O módulo implementa comunicação GLINK entre processadores, gerenciamento de memória compartilhada e notificações de reinício. Os 50 símbolos de função, 81 CRCs de importação, 16 exportações, dependência declarada e seções e relocações verificadas coincidem com o original. As seis entradas da tabela de bugs coincidem com números de linha ignorados. Doze verificações simuladas de memória e despertar passaram. A assinatura PKCS#7 local Coding-BR foi verificada.

O código usa três objetos na ordem original. A limpeza de `ack_pending` após o envio do reconhecimento foi inferida da função RX original. A propriedade dos símbolos de logging IPC foi inferida da dependência `qcom_ipc_logging`. O binário desse provedor não está disponível para comparação direta. O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel, o firmware e a comunicação real permanecem sem teste. Nada foi instalado ou gravado no aparelho.

## English

**Offline comparison passed with ABI review pending.** The module implements interprocessor GLINK communication, shared memory management and restart notifications. All 50 function symbols, 81 import CRCs, 16 exports, the declared dependency, and checked sections and relocations match the original. The six bug-table entries match with source lines ignored. Twelve simulated memory and wakeup checks passed. The local Coding-BR PKCS#7 signature was verified.

The build uses three objects in the original order. Clearing `ack_pending` after sending the acknowledgment was inferred from the original RX function. IPC logging symbol ownership was inferred from the `qcom_ipc_logging` dependency. The provider binary is unavailable for direct comparison. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance, firmware and real communication remain untested. Nothing was installed or written to the device.

[Fontes / Sources](../references/nx809j-qcom-glink/SOURCE.md) · [Código / Code](../drivers/qcom_glink/) · [Auditoria / Audit](../validation/qcom-glink-candidate.json) · [Funções / Functions](../validation/qcom-glink-function-comparison.json) · [Seções / Sections](../validation/qcom-glink-runtime-comparison.json) · [Tabela de bugs / Bug table](../validation/qcom-glink-bug-comparison.json) · [Certificado / Certificate](../certificates/coding-br-qcom-glink.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcom_glink.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_qcom_glink.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, Python com pyelftools e compilador C local. O script gera um candidato sem assinatura.

Requires Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler. The script produces an unsigned candidate.
