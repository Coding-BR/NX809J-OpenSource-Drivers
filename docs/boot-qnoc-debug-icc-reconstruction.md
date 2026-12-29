# QoS, símbolos e interconexão / QoS, symbols and interconnect

## Português

Três módulos de `vendor_boot` passaram na comparação offline. As funções nomeadas coincidem em bytes brutos, as seções e relocações coincidem após normalização e os CRCs de importação e exportação conferem.

| Módulo | Funções | Importações | Exportações | Evidências |
|---|---:|---:|---:|---|
| `qnoc-qos` | 1/1 | 2/2 | 2/2 | [Resumo](../validation/boot-qnoc-qos-candidate.json) · [Seções](../validation/boot-qnoc-qos-runtime.json) |
| `debug_symbol` | 3/3 | 10/10 | 2/2 | [Resumo](../validation/boot-debug_symbol-candidate.json) · [Seções](../validation/boot-debug_symbol-runtime.json) |
| `icc-clk` | 6/6 | 19/19 | 3/3 | [Resumo](../validation/boot-icc-clk-candidate.json) · [Seções](../validation/boot-icc-clk-runtime.json) |

Os CRCs de importação vieram de objetos compilados do kernel. A fonte pública é da LineageOS SM8850. Os manifestos registram cada arquivo e seu hash, os provedores do kernel e as opções de compilação estão nos Makefiles.

As três candidatas estão sem assinatura e sem BTF por falta de `vmlinux`. A aceitação pelo kernel e a operação física permanecem sem teste. Nada foi instalado ou carregado no aparelho.

## English

Three `vendor_boot` modules passed offline comparison. Named functions match in raw bytes, sections and relocations match after normalization, and import and export CRCs match.

| Module | Functions | Imports | Exports |
|---|---:|---:|---:|
| `qnoc-qos` | 1/1 | 2/2 | 2/2 |
| `debug_symbol` | 3/3 | 10/10 | 2/2 |
| `icc-clk` | 6/6 | 19/19 | 3/3 |

Import CRCs came from source-built kernel objects. The public sources are from LineageOS SM8850. The manifests record file hashes and kernel providers, and the Makefiles record build flags.

All three candidates are unsigned and lack BTF because `vmlinux` was unavailable. Kernel acceptance and physical operation remain untested. Nothing was installed or loaded on the device.

## Fontes e relatórios / Sources and reports

[qnoc-qos](../references/nx809j-boot-candidates/qnoc-qos.json) · [debug_symbol](../references/nx809j-boot-candidates/debug_symbol.json) · [icc-clk](../references/nx809j-boot-candidates/icc-clk.json)

Os arquivos `boot-*-functions.json` e `boot-*-import-providers.json` em [validation](../validation/) preservam as comparações por função e símbolo. / The corresponding files preserve per-function and per-symbol comparisons.

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/prepared-build \
VENDOR_BOOT=/path/full_vendor_boot BOOT_MANIFEST=/path/FULL_VENDOR_BOOT_MANIFEST.json \
OUT=/path/new-qnoc-build TEST_PYTHON=/path/venv/bin/python \
bash tools/build_boot_candidate.sh qnoc-qos
~~~

Substitua o nome por `debug_symbol` ou `icc-clk` para os outros módulos. Use uma saída nova sem espaços ou parênteses, Clang Android r536225, kmod e Python com pyelftools. / Substitute the module name for the other builds. Use a new output directory without spaces or parentheses, Android Clang r536225, kmod and Python with pyelftools.
