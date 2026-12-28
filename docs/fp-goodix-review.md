# fp_goodix · Revisão offline / Offline review

## Português

**Candidata parcial compilada.** A base pública Coding-BR foi fixada e comparada novamente com o módulo OEM local. Os 30 nomes de funções estão presentes. Em 25 nomes os bytes brutos coincidem antes da aplicação de relocações. Os cinco nomes com diferenças são `gf_compat_ioctl`, `gf_ioctl`, `gf_open`, `gf_parse_dts` e `gf_probe`. Em `gf_compat_ioctl`, a inspeção mostra a mesma sequência de operações e um deslocamento diferente no desvio para `gf_ioctl`.

Os 74 CRCs de importação e 23 etiquetas KCFI identificadas coincidem. Nome, licença, dependências e aliases coincidem. O `vermagic` difere. Os provedores locais `zlog_common` e `panel_event_notifier` foram conferidos diretamente. O objeto normalizado ainda diverge.

A candidata usa explicitamente o cabeçalho local do notificador de painel e habilita essa interface na compilação. Duas compilações limpas produziram o mesmo hash. Os testes de host passaram duas vezes. A emulação ARM64 comparou 270 casos selecionados de IRQ, reset e alimentação com serviços GPIO e regulador simulados. Os testes de host usam a própria fonte candidata e suas respostas simuladas.

As diferenças de `gf_ioctl`, `gf_open`, `gf_parse_dts` e `gf_probe` ainda exigem revisão de fluxo e caminhos de erro. O sensor, o painel, o gerenciamento de recursos e a aceitação pelo kernel permanecem sem validação física. BTF foi omitido pela ausência de `vmlinux`. Nada foi assinado, carregado ou instalado. O smartphone não foi acessado.

## English

**Partial compiled candidate.** The pinned public Coding-BR reconstruction was checked again against the local OEM module. All 30 function names are present. Raw bytes match for 25 names before relocations. The five differing names are `gf_compat_ioctl`, `gf_ioctl`, `gf_open`, `gf_parse_dts` and `gf_probe`. Inspection of `gf_compat_ioctl` shows the same operation sequence with a different branch displacement to `gf_ioctl`.

All 74 import CRCs and 23 identified KCFI tags match. Name, license, dependencies and aliases match. `vermagic` differs. The local `zlog_common` and `panel_event_notifier` providers were checked directly. The normalized object still differs.

The candidate explicitly selects the local panel notifier header and enables the interface in its build. Two clean builds produced the same hash. Host tests passed twice. ARM64 emulation compared 270 selected IRQ, reset and power cases with mocked GPIO and regulator services. Host tests use the candidate source and its simulated responses.

Differences in `gf_ioctl`, `gf_open`, `gf_parse_dts` and `gf_probe` still need control-flow and error-path review. The sensor, panel, resource management and kernel acceptance remain physically unverified. BTF was omitted without `vmlinux`. Nothing was signed, loaded or installed. The phone was not accessed.

## Evidências / Evidence

[Fontes / Sources](../references/coding-br-fp-goodix/SOURCE.md) · [Código / Code](../drivers/fp_goodix/) · [Funções / Functions](../validation/fp-goodix-offline-functions.json) · [CRCs](../validation/fp-goodix-offline-versions.json) · [KCFI](../validation/fp-goodix-offline-kcfi.json) · [Provedores / Providers](../validation/fp-goodix-offline-providers.json) · [Emulação / Emulation](../validation/fp-goodix-offline-emulation.json) · [Runtime](../validation/fp-goodix-offline-runtime.json) · [Reprodução / Reproducibility](../validation/fp-goodix-reproducibility.json)

## Reprodução / Reproduction

Execute [build_fp_goodix_review.sh](../tools/build_fp_goodix_review.sh) com `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `PROVIDER_DIR` e `OUT` definidos. Use uma saída nova e LLVM Android no `PATH`. O Python requer pyelftools e Unicorn. Os testes de host usam Clang ou `HOST_CC`. / Set those variables, use a new output directory and put Android LLVM on `PATH`. Python requires pyelftools and Unicorn. Host tests use Clang or `HOST_CC`.
