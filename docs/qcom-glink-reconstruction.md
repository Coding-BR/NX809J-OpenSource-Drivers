> [GLINK SMEM com exportações desta variante / GLINK SMEM using exports from this variant](qcom-glink-smem-source-review.md)

> **Revisão posterior / Later review** — [Ligação com fontes recompiladas / Source-linked build](qrtr-smd-source-link.md).

# qcom_glink · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qcom-glink-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline com revisão de ABI pendente.** O módulo implementa comunicação GLINK entre processadores. A nova compilação coincide em 49/50 funções brutas, 81/81 CRCs de importação, 16/16 exportações e metadados. As seis entradas de bugs coincidem ao ignorar números de linha. A comparação normalizada diverge após a correção de limites descrita abaixo.

Em `qcom_glink_prepare_da_for_cpu`, o original reduz o deslocamento a um inteiro de 32 bits. Isso permite que certos endereços com bits altos sejam tratados como endereços da região registrada. A soma do deslocamento com o comprimento também pode transbordar. A candidata mantém o deslocamento em 64 bits e compara o comprimento com o espaço restante antes de sincronizar a memória.

Passaram 10.584 cenários ARM64 com DMA e travas simulados. Em 1.221 casos, a candidata rejeitou um resultado fora da faixa aceito pelo original. Também passaram 3.362 verificações de limites no computador, além dos testes de memória e despertar. Três compilações limpas produziram o mesmo SHA-256.

A correção altera deliberadamente uma função. O tempo de vida das regiões, a concorrência, o firmware e a comunicação física permanecem sem teste. O binário e os CRCs em execução do provedor IPC seguem sem comparação direta. O BTF não foi gerado por falta de vmlinux. A candidata atual está sem assinatura e não foi instalada. Nada foi gravado no aparelho.

## English

**Offline candidate with ABI review pending.** The module implements interprocessor GLINK communication. The new build matches 49/50 raw functions, 81/81 import CRCs, 16/16 exports and metadata. Six bug entries match when source lines are ignored. Normalized comparison differs after the bounds correction below.

In `qcom_glink_prepare_da_for_cpu`, the original narrows the offset to a 32-bit integer. Certain addresses with high bits can consequently be treated as belonging to the registered region. Adding the offset and length can also wrap. The candidate keeps the offset in 64 bits and compares the length against the remaining space before synchronizing memory.

10,584 ARM64 scenarios passed with mocked DMA and locks. In 1,221 cases the candidate rejected an out-of-range result accepted by the original. 3,362 host bounds checks also passed alongside memory and wakeup checks. Three clean builds produced the same SHA-256.

The fix deliberately changes one function. Mapping lifetime, concurrency, firmware and physical communication remain untested. The IPC provider binary and live CRCs remain unavailable for direct comparison. BTF was unavailable without vmlinux. The current candidate is unsigned and was not installed. Nothing was written to the device.

[Fontes / Sources](../references/nx809j-qcom-glink/SOURCE.md) · [Código / Code](../drivers/qcom_glink/) · [Revisão / Review](../validation/qcom-glink-offline-review.json) · [Funções / Functions](../validation/qcom-glink-offline-functions.json) · [Emulação / Emulation](../validation/qcom-glink-offline-arm64.json) · [Registro anterior / Earlier record](../validation/qcom-glink-candidate.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcom_glink.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_qcom_glink.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools, Unicorn e compilador C local. O script gera uma candidata sem assinatura. / Requires Android Clang 19 r536225, ARM64 kernel build files, pyelftools, Unicorn and a host C compiler. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-qcom-glink-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
