# zte_reboot_ext · Revisão offline / Offline review

[Português](#português) · [English](#english)

## Português

**Parcial, sem instalação.** A candidata compila para ARM64. Os 32/32 CRCs de importação, a dependência `qcom_q6v5` e os campos de nome, licença, aliases e vermagic coincidem na configuração isolada. Há 11/14 funções idênticas em bytes. `entry_panic`, `save_panic_buf_data_to_nvmem` e `zte_reboot_ext_probe` ainda diferem. As seções e relocações normalizadas também divergem.

A revisão de `entry_panic` conserva a decisão de validade do formato para evitar uma segunda chamada a `strlen`. A emulação ARM64 passou em 4.441 cenários, incluindo 768 combinações de falhas das quatro células NVMEM, notificação de pânico e remoção. Compara buffers, escritas simuladas, decisões de serviços e argumentos tipados dos logs do driver. Os argumentos do formato de pânico fornecido pelo chamador permanecem sem comparação.

Duas compilações limpas produziram o mesmo SHA-256 sem assinatura, `f8724b76a962aba68020d6019b377946661a83abb21d737532c0ab4e99fd75ca`. A geração de BTF foi omitida por falta de vmlinux. O compilador local difere do original. O arquivo Module.symvers do kernel não estava disponível, portanto os CRCs vieram do conjunto de diagnóstico e foram comparados com o original. Não foram testados o carregamento pelo kernel, pânico real, NVMEM ou hardware. Assinaturas anteriores são históricas e não validam esta candidata.

## English

**Partial, not installed.** The ARM64 candidate builds. All 32/32 import CRCs, the `qcom_q6v5` dependency, and name, license, aliases and vermagic match in the isolated configuration. 11/14 functions match byte for byte. `entry_panic`, `save_panic_buf_data_to_nvmem` and `zte_reboot_ext_probe` differ. Normalized sections and relocations also differ.

The `entry_panic` revision retains format validity to avoid a second `strlen` call. ARM64 emulation passed 4,441 scenarios, including 768 combinations of four NVMEM cell states, panic notification and removal. It compares buffers, simulated writes, service decisions and typed driver log arguments. Caller-supplied panic format arguments remain unverified.

Two clean builds produced the same unsigned SHA-256 shown above. BTF was skipped because vmlinux was unavailable. The local compiler differs from the stock compiler. The kernel output lacked Module.symvers, so CRCs came from the diagnostic set and were compared with stock. Kernel loading, real panic, NVMEM and hardware remain untested. Earlier signatures are historical and do not validate this candidate.

## Evidências / Evidence

[Revisão](../validation/zte-reboot-ext-offline-review.json) · [Emulação](../validation/zte-reboot-ext-offline-emulation.json) · [CRCs](../validation/zte-reboot-ext-offline-versions.json) · [Funções](../validation/zte-reboot-ext-offline-functions.json) · [Seções](../validation/zte-reboot-ext-offline-runtime.json) · [Metadados](../validation/zte-reboot-ext-offline-metadata.json) · [Ghidra](../validation/zte-reboot-ext-ghidra-review.json) · [Fontes](../references/nx809j-zte-reboot-ext-review/SOURCE.md) · [Código](../drivers/zte_reboot_ext/)

## Reproduzir / Reproduce

```sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/zte_reboot_ext.ko PROVIDER_DIR=/path/stock-modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_zte_reboot_ext_partial.sh
```

Python requires pyelftools and Unicorn. The script builds locally and does not access the device.
