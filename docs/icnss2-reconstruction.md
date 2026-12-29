> [Ensaio no aparelho / Device trial](icnss2-device-trial.md)

# icnss2 · Revisão offline / Offline review

## Português

**Comparação offline aprovada. A revisão abaixo precede a instalação do arquivo.** O código público OnePlus SM8850 fornece a candidata do controlador de plataforma WLAN.

As 238 funções coincidem em bytes brutos. Os 298 CRCs de importação e 60 de exportação coincidem. Nome, licença, dependências, aliases e `vermagic` coincidem. O módulo original também informa `built_with=DDK`, ausente na candidata.

A comparação normalizada passou após resolver referências a símbolos locais repetidos, tabelas GPIO, strings e dados anônimos. Foram comparadas as relocações, alternativas ARM64, prefixos KCFI, tabelas de desenrolamento, exportações e dados alocados. Sete entradas da tabela de BUG e 14 etiquetas de alocação diferem nos números de linha de origem. Essas diferenças estão registradas no relatório. Os demais campos verificados coincidem.

Os testes do comparador rejeitaram alterações de código, referência e flags de BUG. Uma alteração de número de linha foi aceita e registrada. Passaram também 384 conjuntos de estado e configuração e 50 consultas de nomes de eventos em emulação ARM64.

O cabeçalho QMI público SM8850 é selecionado explicitamente. As posições de `qmi_txn.result`, `ei`, `dest`, `qmi_handle.txns` e `txn_lock` foram verificadas no provedor original e fixadas por verificações de compilação.

Seis provedores locais foram conferidos diretamente. A propriedade de oito símbolos de `qcom_ipc_logging`, `socinfo`, `pinctrl-msm` e `qcom_aoss` permanece inferida. Seus CRCs coincidem com a tabela de diagnóstico e o módulo original. Os quatro binários desses provedores não estavam disponíveis na coleta.

Duas compilações limpas produziram o mesmo SHA-256 `b3271c2859f21bd62f746c3cd67d2b9f967f67e8ecc201843931c3ad1518a818`. O BTF foi omitido pela ausência de vmlinux. A candidata está sem assinatura. Firmware, comunicação QMI real, DMA, interrupções, energia, recuperação, Wi-Fi e aceitação pelo kernel permanecem sem teste. Nenhum acesso ao smartphone ocorreu nesta revisão.

## English

**Offline comparison passed. The review below predates file installation.** The public OnePlus SM8850 source supplies the WLAN platform driver candidate.

All 238 raw function bodies, 298 import CRCs and 60 export CRCs match. Name, license, dependencies, aliases and `vermagic` match. The stock module also reports `built_with=DDK`, which is absent from the candidate.

Normalized comparison passed after resolving repeated local symbols, GPIO tables, strings and anonymous data. It covers relocations, ARM64 alternatives, KCFI prefixes, unwind tables, exports and allocated data. Seven BUG entries and 14 allocation tags differ in source-line numbers. The report records those differences. Other checked fields match.

Normalizer tests rejected changes to code, references and BUG flags. A source-line change was accepted and reported. ARM64 emulation also passed 384 state and configuration sets and 50 event-name queries.

The candidate explicitly selects the public SM8850 QMI header. The stock provider established the offsets of `qmi_txn.result`, `ei`, `dest`, `qmi_handle.txns` and `txn_lock`, which compile-time checks enforce.

Six local providers were checked directly. Ownership of eight symbols from `qcom_ipc_logging`, `socinfo`, `pinctrl-msm` and `qcom_aoss` remains inferred. Their CRCs match the diagnostic table and stock module. The four provider binaries were unavailable in the collection.

Two clean builds produced SHA-256 `b3271c2859f21bd62f746c3cd67d2b9f967f67e8ecc201843931c3ad1518a818`. BTF was omitted without vmlinux. The candidate is unsigned. Firmware, real QMI communication, DMA, interrupts, power, recovery, Wi-Fi and kernel acceptance remain untested. This review did not access the phone.

## Evidências / Evidence

[Fontes / Sources](../references/oneplus-sm8850-icnss2/SOURCE.md) · [Código / Code](../drivers/icnss2/) · [Funções / Functions](../validation/icnss2-offline-functions.json) · [CRCs](../validation/icnss2-offline-versions.json) · [Provedores / Providers](../validation/icnss2-offline-providers.json) · [Emulação / Emulation](../validation/icnss2-offline-emulation.json) · [Runtime normalizado / Normalized runtime](../validation/icnss2-offline-runtime.json) · [Comparação bruta / Raw comparison](../validation/icnss2-offline-runtime-raw.json) · [Testes do comparador / Normalizer tests](../validation/icnss2-normalizer-tests.json) · [Reprodução / Reproducibility](../validation/icnss2-reproducibility.json)

## Reprodução / Reproduction

Execute [build_icnss2_review.sh](../tools/build_icnss2_review.sh) com `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `PROVIDER_DIR` e `OUT` definidos. Use uma saída nova e LLVM Android no `PATH`. O Python requer pyelftools e Unicorn. / Set those variables, use a new output directory and put Android LLVM on `PATH`. Python requires pyelftools and Unicorn. The script performs local builds and comparisons only.

## Candidato assinado / Signed candidate

[Avaliação assinada / Signed assessment](../validation/icnss2-candidate.json) · [Comparação normalizada / Normalized comparison](../validation/icnss2-signed-runtime.json) · [Certificado / Certificate](../certificates/coding-br-icnss2-trial.pem).
