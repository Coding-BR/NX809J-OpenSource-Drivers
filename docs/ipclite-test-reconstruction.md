# ipclite_test · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> [Ensaio no aparelho / Device trial](ipclite-test-device-trial.md) confirmou o arquivo instalado e o boot. O módulo permaneceu não carregado. / The file and boot were verified. The module remained unloaded.

## Português

**Correspondência de layout offline.** Este módulo contém testes de comunicação IPCLITE entre processadores. A fonte pública OnePlus SM8850 foi compilada localmente para ARM64.

- Coincidiram 24/24 funções, 45/45 CRCs importados e as dependências declaradas. O módulo não exporta símbolos.
- A comparação normalizada aprovou relocações, dados nomeados, strings e 24 registros de desenrolamento de pilha.
- A opção `CONFIG_EXTENSIBLE_GLCOREDATA=1` foi inferida pelo tamanho da região global do original. Sem ela, o objeto correspondente diverge.
- Passaram 11 verificações simuladas de codificação de mensagens e seleção de hosts. A assinatura CMS local foi verificada.
- O BTF não foi gerado sem `vmlinux`. A aceitação pelo kernel e o funcionamento com os processadores seguem sem teste. O módulo inclui casos de teste de reinicialização de subsistemas. Não foi instalado nem executado no aparelho.

[Fontes](../references/nx809j-ipclite-test/SOURCE.md) · [Código](../drivers/ipclite-test/) · [Auditoria](../validation/ipclite-test-candidate.json) · [Funções](../validation/ipclite-test-functions.json) · [Seções](../validation/ipclite-test-runtime.json) · [Layout](../validation/ipclite-test-layout.json) · [Testes](../validation/ipclite-test-host-test.txt) · [Certificado](../certificates/coding-br-ipclite-test.pem)

## English

**Offline layout match.** This module contains IPCLITE interprocessor communication tests. The public OnePlus SM8850 source was built locally for ARM64.

- All 24 functions, 45 import CRCs and declared dependencies match. The module exports no symbols.
- Normalized comparison passed for relocations, named data, strings and 24 stack unwind records.
- `CONFIG_EXTENSIBLE_GLCOREDATA=1` was inferred from the stock global region size. Without it, the corresponding object differs.
- 11 simulated message encoding and host selection checks passed. The local CMS signature was verified.
- BTF was unavailable without `vmlinux`. Kernel acceptance and operation across processors remain untested. The module contains subsystem restart test cases. It was never installed or run on the device.

[Sources](../references/nx809j-ipclite-test/SOURCE.md) · [Code](../drivers/ipclite-test/) · [Audit](../validation/ipclite-test-candidate.json) · [Functions](../validation/ipclite-test-functions.json) · [Sections](../validation/ipclite-test-runtime.json) · [Layout](../validation/ipclite-test-layout.json) · [Tests](../validation/ipclite-test-host-test.txt) · [Certificate](../certificates/coding-br-ipclite-test.pem)

## Reproduzir / Reproduce

```sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/ipclite_test.ko PROVIDER_DIR=/path/stock-modules \
OUT=/tmp/ipclite-test-review TEST_PYTHON=python3 bash tools/build_ipclite_test.sh
```

Use uma pasta de saída nova sem espaços ou parênteses. O script produz uma candidata sem assinatura e relatórios locais. Requer LLVM, Python, pyelftools e kmod. / Use a new output directory without spaces or parentheses. The script produces an unsigned candidate and local reports. LLVM, Python, pyelftools and kmod are required.
