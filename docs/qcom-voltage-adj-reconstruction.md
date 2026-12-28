# qcom_voltage_adj · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qcom-voltage-adj-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** As 10/10 funções, os 24/24 CRCs de importação, os bytes das seções de execução verificadas e as relocações coincidem. Duas compilações independentes produziram o mesmo arquivo antes da assinatura Coding-BR. A assinatura PKCS#7 foi validada e passaram 349 cenários ARM64.

Os dois caminhos de escrita agora passam pela mesma função, que prepara os índices antes de adquirir o mutex. Os dois CRCs de exportação e as classes GPL coincidem. A emulação cobre todos os 256 valores de leitura, 64 pares de índices, 12 valores adicionais de debugfs e 17 cenários básicos. O teste de inicialização parte da memória zerada. Como no original, o callback debugfs retorna zero mesmo quando a escrita falha. Nenhum registrador físico foi acessado.

O SHA-256 do arquivo no NX809J e o Build ID em execução correspondem ao original. A versão recompilada usa o prefixo de kernel em execução e o original usa `6.12.23-maybe-dirty-4k`. As demais opções de `vermagic` coincidem. Os CRCs importados vêm da tabela diagnóstica. O novo arquivo não foi carregado. A aceitação pelo kernel e o funcionamento físico continuam pendentes.

## English

**Offline comparison passed.** All 10/10 functions, 24/24 import CRCs, selected runtime section bytes and relocations match. Two independent builds produced identical unsigned files. The Coding-BR PKCS#7 signature was verified and 349 ARM64 cases passed.

Both write paths now share a function that packs the indices before acquiring the mutex. Both export CRCs and GPL export classes match. Emulation covers all 256 read values, 64 valid index pairs, 12 additional debugfs inputs and 17 base cases. Probe starts with zeroed memory. As in stock, the debugfs callback returns zero even on a write error. No hardware register was accessed.

The installed file hash and running build ID match the original. The rebuild uses the running kernel release prefix while the original uses `6.12.23-maybe-dirty-4k`. Other vermagic flags match. Import CRCs use the diagnostic symbol table. The rebuilt file was never loaded. Kernel acceptance and hardware functionality remain untested.

## Evidências / Evidence

[Fontes / Sources](../references/nx809j-qcom-voltage-adj/SOURCE.md) · [Código / Code](../drivers/qcom_voltage_adj/) · [Referência no aparelho / Device reference](../references/oneplus-sm8850-recovery/device-reference.json) · [Compilação / Build](../tools/build_qcom_voltage_adj.sh) · [Reprodução / Reproduction](../references/oneplus-sm8850-recovery/SOURCE.md)

[Auditoria / Audit](../validation/qcom-voltage-adj-candidate.json) · [Funções / Functions](../validation/qcom-voltage-adj-function-comparison.json) · [Seções / Sections](../validation/qcom-voltage-adj-runtime-comparison.json) · [Dependências / Dependencies](../validation/qcom-voltage-adj-checks.json) · [Emulação / Emulation](../validation/qcom-voltage-adj-emulation.json) · [Repetição / Repeat builds](../validation/qcom-voltage-adj-reproducibility.json) · [Certificado / Certificate](../certificates/coding-br-qcom-voltage-adj.pem) · [Versão anterior / Previous result](https://github.com/Coding-BR/NX809J-OpenSource-Drivers/blob/1d0926a8b108ab0a0fe7bbfd534e28b151284879/docs/qcom-voltage-adj-reconstruction.md)
