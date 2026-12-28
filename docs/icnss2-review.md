# icnss2 · Revisão offline / Offline review

## Português

**Candidata compilada, com integração pendente.** A base pública OnePlus SM8850 fornece o código do controlador de plataforma WLAN. A candidata contém 238/238 nomes de funções e os bytes brutos de cada função coincidem com o original. Os bytes são comparados antes da aplicação das relocações. Os 298 CRCs de importação e 60 de exportação coincidem. Nome, licença, dependências e aliases coincidem após ordenar as listas. O `vermagic` difere.

A primeira compilação usava o cabeçalho QMI do kernel local e produzia posições diferentes para campos internos. A candidata atual usa explicitamente o cabeçalho QMI público da base SM8850. As posições de `qmi_txn.result`, `ei` e `dest` foram verificadas nas instruções de `qmi_helpers` original e fixadas por verificações de compilação. O mesmo foi feito para `qmi_handle.txns` e `txn_lock`. Isso recuperou as posições observadas para o estado e a configuração privada de ICNSS2. A comparação de código bruto passou de 71 para 238 funções.

Passaram 384 conjuntos de estado e configuração e 50 consultas de nomes de eventos em emulação ARM64. Os testes cobrem consultas selecionadas. O objeto normalizado ainda diverge em relocações e seções de dados. Não foi demonstrada equivalência integral.

Seis provedores locais tiveram seus CRCs comparados diretamente. A atribuição de oito símbolos a `qcom_ipc_logging`, `socinfo`, `pinctrl-msm` e `qcom_aoss` permanece inferida a partir das dependências e do código público. Os CRCs correspondem à tabela de diagnóstico e ao módulo original. Os quatro binários desses provedores não estavam disponíveis na coleta local.

Duas compilações limpas produziram o SHA-256 `518e8d0ed988cd0e7a054a174d8ca90b7290dce33308beddeca0fd998efbf78a`. O compilador difere do usado no kernel local. BTF foi omitido pela ausência de `vmlinux`. Firmware, comunicação QMI real, DMA, interrupções, energia, recuperação, Wi-Fi e aceitação pelo kernel permanecem sem teste. Nada foi assinado, carregado ou instalado. O smartphone não foi acessado.

## English

**Compiled candidate, with integration pending.** The public OnePlus SM8850 base supplies the WLAN platform driver. All 238 function names and their raw bytes match stock. Raw bytes are compared before relocations. All 298 import and 60 export CRCs match. Name, license, dependencies and aliases match after sorting. `vermagic` differs.

The first build used the local kernel QMI header and produced different internal offsets. The current candidate explicitly uses the public SM8850 QMI header. The stock `qmi_helpers` instructions establish the offsets of `qmi_txn.result`, `ei` and `dest`, and of `qmi_handle.txns` and `txn_lock`. Compile-time assertions check those offsets. This restored the observed ICNSS2 private state and configuration offsets. Raw function matches increased from 71 to 238.

ARM64 emulation matched 384 state and configuration sets and 50 event-name queries. These tests cover selected queries. Normalized object comparison still differs in relocations and data sections. Full equivalence remains unproven.

Six local providers were checked directly. Ownership of eight symbols assigned to `qcom_ipc_logging`, `socinfo`, `pinctrl-msm` and `qcom_aoss` remains inferred from dependencies and public source. Their CRCs match the diagnostic table and stock module. The four provider binaries were unavailable in the local collection.

Two clean builds produced the same SHA-256 above. The compiler differs from the local kernel build and BTF was skipped without `vmlinux`. Firmware, real QMI communication, DMA, interrupts, power, recovery, Wi-Fi and kernel acceptance remain untested. Nothing was signed, loaded or installed. The phone was not accessed.

## Evidências / Evidence

[Fontes / Sources](../references/oneplus-sm8850-icnss2/SOURCE.md) · [Código / Code](../drivers/icnss2/) · [Funções / Functions](../validation/icnss2-offline-functions.json) · [CRCs](../validation/icnss2-offline-versions.json) · [Provedores / Providers](../validation/icnss2-offline-providers.json) · [Emulação / Emulation](../validation/icnss2-offline-emulation.json) · [Runtime](../validation/icnss2-offline-runtime.json) · [Reprodução / Reproducibility](../validation/icnss2-reproducibility.json)

## Reprodução / Reproduction

Execute [build_icnss2_review.sh](../tools/build_icnss2_review.sh) com `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `PROVIDER_DIR` e `OUT` definidos. Use uma saída nova e LLVM Android no `PATH`. O Python requer pyelftools e Unicorn. / Set those variables, use a new output directory and put Android LLVM on `PATH`. Python requires pyelftools and Unicorn. The script performs local builds and comparisons only.
