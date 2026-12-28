# ipclite · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](ipclite-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência de execução offline.** O módulo gerencia comunicação por memória compartilhada entre processadores. A fonte pública OnePlus SM8850 foi compilada localmente para ARM64.

- Coincidiram 56/56 funções, 50/50 CRCs importados e 22/22 CRCs exportados. As dependências declaradas coincidem.
- A comparação de seções e relocações passou. A opção `CONFIG_EXTENSIBLE_GLCOREDATA=1` reproduziu o tamanho da região global do original e foi inferida a partir desse objeto.
- Passaram 1.058 verificações simuladas de disponibilidade e cópia circular da fila. Os testes usam memória comum e não validam barreiras de memória ou comunicação real entre processadores.
- A assinatura CMS local foi verificada com um certificado de teste Coding-BR. O BTF não foi gerado por falta de `vmlinux`. O prefixo da versão do kernel difere e a aceitação pelo kernel permanece sem teste.
- Nenhuma instalação ou gravação foi feita no aparelho.

[Fontes](../references/nx809j-ipclite/SOURCE.md) · [Código](../drivers/ipclite/) · [Auditoria](../validation/ipclite-candidate.json) · [Funções](../validation/ipclite-functions.json) · [CRCs](../validation/ipclite-versions.json) · [Seções](../validation/ipclite-runtime.json) · [Testes](../validation/ipclite-host-test.txt) · [Certificado](../certificates/coding-br-ipclite.pem)

## English

**Offline runtime match.** This module manages shared-memory communication between processors. The public OnePlus SM8850 source was built locally for ARM64.

- All 56 functions, 50 import CRCs and 22 export CRCs match. Declared dependencies match.
- Section and relocation comparison passed. `CONFIG_EXTENSIBLE_GLCOREDATA=1` reproduced the stock global region size and was inferred from that object.
- 1,058 simulated FIFO availability and circular copy checks passed. The tests use ordinary memory and do not validate memory barriers or real interprocessor communication.
- The local CMS signature was verified with a Coding-BR test certificate. BTF was unavailable without `vmlinux`. The kernel release prefix differs and kernel acceptance remains untested.
- No installation or device write occurred.

[Sources](../references/nx809j-ipclite/SOURCE.md) · [Code](../drivers/ipclite/) · [Audit](../validation/ipclite-candidate.json) · [Functions](../validation/ipclite-functions.json) · [CRCs](../validation/ipclite-versions.json) · [Sections](../validation/ipclite-runtime.json) · [Tests](../validation/ipclite-host-test.txt) · [Certificate](../certificates/coding-br-ipclite.pem)

## Reproduzir / Reproduce

```sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/ipclite.ko OUT=/tmp/ipclite-review \
TEST_PYTHON=python3 bash tools/build_ipclite.sh
```

Use uma pasta de saída nova sem espaços ou parênteses. O script produz uma candidata sem assinatura e relatórios locais. Requer LLVM, Python, pyelftools e kmod. / Use a new output directory without spaces or parentheses. The script produces an unsigned candidate and local reports. LLVM, Python, pyelftools and kmod are required.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-ipclite-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
