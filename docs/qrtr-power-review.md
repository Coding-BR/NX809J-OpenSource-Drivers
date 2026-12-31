# QRTR · revisão de energia e CRCs

> **Revisão posterior / Later review** — [Comparação da variante de rastreamento](qrtr-stock-trace-review.md) reproduz o código observado na saída, com risco de descarregamento. A variante abaixo preserva a limpeza. / The later trace comparison matches the observed exit path, with an unload risk. The variant below retains cleanup.

## Português

A investigação cruzou o módulo original do NX809J, o kernel local e [fontes públicas fixadas por revisão](../references/qrtr-web-crosscheck-2026-12-31.json). O commit do kernel comum corresponde ao identificador `f1bdb13583da` exibido pelo aparelho. Os arquivos QRTR dessa revisão são iguais aos do kernel local. A variante de fornecedor usada como base continua sendo a OnePlus já registrada em [sources.json](../references/nx809j-qrtr-source-abi/sources.json).

O cabeçalho `trace/events/power.h` altera a visibilidade dos tipos para `gendwarfksyms`. Sua inclusão, necessária ao rastreamento de suspensão observado no original, fez os três CRCs de endpoint coincidirem. A documentação oficial explica o papel das informações DWARF na geração dos CRCs [Linux](https://docs.kernel.org/kbuild/gendwarfksyms.html) e o acompanhamento de ABI [Android](https://source.android.com/docs/core/architecture/kernel/abi-monitor).

A [revisão aplicada](../references/nx809j-qrtr-source-review/power-debug-review.patch) também reproduz o parâmetro `debug_mask`, a observação de suspensão, a saída de diagnóstico e ajustes de XArray identificados no binário. Os ajustes de XArray seguem o código público do kernel comum. O código original do projeto foi preservado.

### Resultado offline

- 145/145 CRCs de importação do original coincidem. Há quatro importações adicionais para remover e sincronizar o rastreamento na saída.
- 8/8 CRCs de exportação e 8/8 prefixos KCFI coincidem.
- 63/65 funções compartilhadas coincidem em bytes. A inicialização e a limpeza diferem pelo tratamento do registro e da remoção do rastreamento.
- A [comparação integral de runtime](../validation/qrtr-power-review-runtime.json) ainda diverge. O provedor de registro IPC usado no vínculo permanece parcial.
- Duas compilações independentes produziram o mesmo SHA-256. O teste local dos auxiliares de depuração passou.

O [resumo](../validation/qrtr-power-review-summary.json), as [funções](../validation/qrtr-power-review-functions.json) e o [KCFI](../validation/qrtr-power-review-kcfi.json) registram os resultados. O aparelho foi consultado apenas para leitura de configuração e estado. Nenhum módulo foi carregado ou substituído.

A variante revisa o comportamento de concorrência do original na busca e remoção de servidores. Antes de qualquer ensaio no aparelho, é necessária uma revisão de tempo de vida dos objetos e do provedor IPC. Os testes locais não comprovam funcionamento em hardware.

### Reprodução

Use o Clang Android r536225, a árvore do kernel e sua saída Kbuild preparada. A base de símbolos [registrada](../validation/qrtr-power-review-base.json) veio da vinculação anterior, com CRCs gerados de fontes do kernel e o provedor IPC parcial. O script confere seu hash e recompila as fontes dos quatro símbolos adicionais. O diretório de saída precisa ser novo.

```bash
tools/build_qrtr_power_review.sh KERNEL_SOURCE KERNEL_OUT \
  validation/qrtr-power-review-base.json NEW_OUTPUT
python3 tests/test_qrtr_power_review.py
```

O módulo resultante é experimental e não foi assinado nem instalado.

## English

The [source record](../references/qrtr-web-crosscheck-2026-12-31.json) pins the public sources and distinguishes reviewed files from the adopted OnePlus base. The common-kernel revision matches the device kernel identifier. Its QRTR sources match the local kernel tree.

Including `trace/events/power.h` for the observed suspend tracing changes type visibility for `gendwarfksyms` and resolves the three endpoint CRC mismatches. The [review patch](../references/nx809j-qrtr-source-review/power-debug-review.patch) also adds the debug parameter, suspend probe and logging behavior, and aligns XArray operations with the common-kernel source.

### Offline result

- All 145 stock import CRCs match. Four extra imports support trace removal and synchronization at unload.
- All eight export CRCs and eight KCFI prefixes match.
- 63 of 65 shared functions match byte for byte. Initialization and cleanup differ in trace registration and removal handling.
- Full [runtime comparison](../validation/qrtr-power-review-runtime.json) still differs. The linked IPC logging provider remains partial.
- Two independent builds were byte-identical. The local debug-helper test passed.

The device was queried read-only. No module was loaded or replaced. Object lifetime during server lookup and removal and the IPC provider need review before a device trial. Hardware behavior remains unverified.

### Reproduction

Use Android Clang r536225, the kernel tree and a prepared Kbuild output. The [base symbol evidence](../validation/qrtr-power-review-base.json) comes from the earlier linked review, with kernel-source CRCs and a partial IPC provider. The script checks its hash and builds the four additional kernel exports. The output directory must be new.

```bash
tools/build_qrtr_power_review.sh KERNEL_SOURCE KERNEL_OUT \
  validation/qrtr-power-review-base.json NEW_OUTPUT
python3 tests/test_qrtr_power_review.py
```

The experimental module remains unsigned and uninstalled.
