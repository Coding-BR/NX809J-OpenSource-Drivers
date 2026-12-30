# synx-driver · Reconstrução parcial / Partial reconstruction

> **Atualização offline / Offline update.** A [ligação com provedores de fonte](synx-source-linked-review.md) reproduziu 105/105 CRCs de importação e 28/28 de exportação. O código ainda diverge. Sem instalação. / Code still differs. No installation.

## Português

**Revisão pendente.** O Synx coordena a sincronização de fences entre clientes e processadores. A candidata local compilou para ARM64 e coincidiu em 105/105 CRCs importados e 28/28 exportados. As dependências declaradas coincidem. Na comparação bruta, 144/216 funções ELF têm bytes idênticos. As seções e relocações ainda divergem.

A candidata combina fontes públicas de diferentes revisões CodeLinaro. A seleção usou comparações locais de funções e instruções. Os CRCs iguais não comprovam equivalência funcional. Há diferenças de código e de registros de depuração que exigem investigação. A assinatura CMS de teste Coding-BR foi verificada localmente. Nenhum módulo foi instalado ou gravado no smartphone.

[Fontes e revisões](../references/nx809j-synx-driver/SOURCE.md) · [Código](../drivers/synx-driver/) · [Resultado](../validation/synx-driver-partial-trial.json) · [Funções](../validation/synx-driver-partial-functions.json) · [CRCs](../validation/synx-driver-partial-versions.json) · [Seções](../validation/synx-driver-partial-runtime.json)

## English

**Review pending.** Synx coordinates fence synchronization across clients and processors. The local ARM64 candidate matched 105/105 import CRCs and 28/28 export CRCs. Declared dependencies match. Raw comparison found identical bytes in 144/216 ELF functions. Sections and relocations still differ.

The candidate combines public CodeLinaro source revisions selected through local function and instruction comparisons. Matching CRCs do not establish functional equivalence. Code and debug logging differences require further investigation. The Coding-BR test CMS signature was verified locally. No module was installed or written to the smartphone.

[Sources and revisions](../references/nx809j-synx-driver/SOURCE.md) · [Code](../drivers/synx-driver/) · [Result](../validation/synx-driver-partial-trial.json) · [Functions](../validation/synx-driver-partial-functions.json) · [CRCs](../validation/synx-driver-partial-versions.json) · [Sections](../validation/synx-driver-partial-runtime.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/synx-driver.ko PROVIDER_DIR=/path/stock-modules \
OUT=/tmp/synx-review TEST_PYTHON=python3 bash tools/build_synx_driver.sh
~~~

Use uma pasta de saída nova, sem espaços ou parênteses. O script gera uma candidata sem assinatura e relatórios. / Use a new output directory without spaces or parentheses. The script produces an unsigned candidate and reports.
