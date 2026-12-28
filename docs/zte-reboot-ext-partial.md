# zte_reboot_ext · Revisão offline / Offline review

[Português](#português) · [English](#english)

## Português

**Parcial, sem instalação.** A candidata compila para ARM64. Os 32/32 CRCs de importação, a dependência `qcom_q6v5` e os campos de nome, licença, aliases e vermagic coincidem na configuração isolada. Há 8/14 funções idênticas em bytes brutos. A comparação não normaliza relocações. As seções e relocações normalizadas também divergem.

A revisão de `entry_panic` conserva a decisão de validade do formato para evitar uma segunda chamada a `strlen`. A emulação ARM64 passou em 4.453 cenários, incluindo 768 combinações de falhas das quatro células NVMEM, notificação de pânico e remoção. Compara buffers, escritas simuladas, decisões de serviços e argumentos tipados dos logs do driver. Oito casos comparam argumentos selecionados do formato de pânico. Quatro casos verificam a diferença deliberada na remoção após falha de registro do kretprobe.

A candidata guarda o resultado do registro e evita desregistrar um kretprobe inativo. O campo adicional aumenta a estrutura privada de 160 para 168 bytes. Duas compilações limpas produziram o mesmo SHA-256 sem assinatura, `89332c5a7ce652c423148c10b379d552e8d5d4736173d9601d5143fe8d9fddfd`. A geração de BTF foi omitida por falta de vmlinux. O compilador local difere do original. O arquivo Module.symvers do kernel não estava disponível, portanto os CRCs vieram do conjunto de diagnóstico e foram comparados com o original. Não foram testados o carregamento pelo kernel, pânico real, NVMEM ou hardware. Assinaturas anteriores são históricas e não validam esta candidata.

## English

**Partial, not installed.** The ARM64 candidate builds. All 32/32 import CRCs, the `qcom_q6v5` dependency, and name, license, aliases and vermagic match in the isolated configuration. Eight of 14 functions match in raw bytes. This comparison does not normalize relocations. Normalized sections and relocations also differ.

The `entry_panic` revision retains format validity to avoid a second `strlen` call. ARM64 emulation passed 4,453 scenarios, including 768 combinations of four NVMEM cell states, panic notification and removal. It compares buffers, simulated writes, service decisions and typed driver log arguments. Eight cases compare selected caller-supplied panic arguments. Four cases check the intentional cleanup difference after failed kretprobe registration.

The candidate records registration success and avoids unregistering an inactive kretprobe. The extra field increases the private structure from 160 to 168 bytes. Two clean builds produced the same unsigned SHA-256 shown above. BTF was skipped because vmlinux was unavailable. The local compiler differs from the stock compiler. The kernel output lacked Module.symvers, so CRCs came from the diagnostic set and were compared with stock. Kernel loading, real panic, NVMEM and hardware remain untested. Earlier signatures are historical and do not validate this candidate.

## Evidências / Evidence

[Revisão](../validation/zte-reboot-ext-offline-review.json) · [Emulação](../validation/zte-reboot-ext-offline-emulation.json) · [CRCs](../validation/zte-reboot-ext-offline-versions.json) · [Funções](../validation/zte-reboot-ext-offline-functions.json) · [Seções](../validation/zte-reboot-ext-offline-runtime.json) · [Metadados](../validation/zte-reboot-ext-offline-metadata.json) · [Ghidra](../validation/zte-reboot-ext-ghidra-review.json) · [Fontes](../references/nx809j-zte-reboot-ext-review/SOURCE.md) · [Código](../drivers/zte_reboot_ext/)

## Reproduzir / Reproduce

```sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/zte_reboot_ext.ko PROVIDER_DIR=/path/stock-modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_zte_reboot_ext_partial.sh
```

Python requires pyelftools and Unicorn. The script builds locally and does not access the device.
