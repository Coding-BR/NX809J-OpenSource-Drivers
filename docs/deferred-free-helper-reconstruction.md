# deferred-free-helper · Reconstrução / Reconstruction

> **Atualização posterior / Later update.** [A compilação correta do escalonador recuperou os CRCs e atualizou esta cadeia](scheduler-kbuild-provider-recovery.md). As limitações descritas abaixo registram a investigação anterior. / The limitations below describe the earlier investigation.

## Português

**Candidata offline com um CRC de origem pendente.** As seis funções nomeadas coincidem em bytes brutos. As seções e relocações comparadas coincidem após normalização. Os 18 CRCs de importação e o CRC de exportação coincidem com o módulo original. Os campos `depends`, `vermagic` e `license` também coincidem.

A fonte [LineageOS SM8850](https://github.com/LineageOS/android_kernel_qcom_sm8850/blob/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/drivers/dma-buf/heaps/deferred-free-helper.c) usa prioridade 19 na chamada a `sched_set_normal`, conforme os bytes do original. A versão OnePlus usava -10 e divergiu na função de inicialização.

Dos 18 CRCs importados, 17 foram reproduzidos de objetos compilados do kernel. Para `sched_set_normal`, o objeto local gerou `0x6f137c35` e o original exige `0x22433bac`. A candidata usa o CRC do original para ligação. A origem exata desse CRC no kernel permanece em investigação. Os valores estão no [registro por símbolo](../validation/deferred-free-import-providers.json).

A candidata está sem assinatura e sem BTF por falta de `vmlinux`. A aceitação pelo kernel e a liberação de memória em execução seguem sem teste. Nada foi instalado ou carregado no aparelho.

## English

**Offline candidate with one unresolved CRC origin.** All six named functions match in raw bytes. Compared sections and relocations match after normalization. All 18 import CRCs and the one export CRC match the original. The `depends`, `vermagic` and `license` fields match.

The [LineageOS SM8850 source](https://github.com/LineageOS/android_kernel_qcom_sm8850/blob/557159b6a0d06f1c6f07ec4c1f22bc9309a113e4/drivers/dma-buf/heaps/deferred-free-helper.c) uses priority 19 in `sched_set_normal`, matching the stock bytes. The OnePlus version used -10 and differed in the initialization function.

Seventeen of the 18 import CRCs were reproduced from compiled kernel objects. The local `sched_set_normal` object generated `0x6f137c35` and stock requires `0x22433bac`. The candidate uses the stock CRC for linking. The exact kernel origin of that CRC remains under investigation. The [per-symbol record](../validation/deferred-free-import-providers.json) preserves both values.

The candidate is unsigned and lacks BTF because `vmlinux` was unavailable. Kernel acceptance and runtime memory freeing remain untested. Nothing was installed or loaded on the device.

## Evidências / Evidence

[Código](../drivers/deferred-free-helper/) · [Fontes](../references/nx809j-deferred-free-helper/sources.json) · [Provedores do kernel](../references/nx809j-deferred-free-helper/kernel-providers.json) · [Resumo](../validation/deferred-free-candidate.json) · [Funções](../validation/deferred-free-functions.json) · [Seções](../validation/deferred-free-runtime.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/prepared-build \
VENDOR_BOOT=/path/full_vendor_boot BOOT_MANIFEST=/path/FULL_VENDOR_BOOT_MANIFEST.json \
OUT=/path/new-deferred-build TEST_PYTHON=/path/venv/bin/python \
bash tools/build_deferred_free_helper.sh
~~~

Use uma saída nova sem espaços ou parênteses, Clang Android r536225, kmod e Python com pyelftools. / Use a new output directory without spaces or parentheses, Android Clang r536225, kmod and Python with pyelftools.
