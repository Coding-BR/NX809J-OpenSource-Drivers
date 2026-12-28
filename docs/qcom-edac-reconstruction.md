# qcom_edac · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qcom-edac-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** As 7/7 funções, os 17/17 CRCs de importação, os bytes das seções de execução verificadas e as relocações coincidem. Duas compilações independentes produziram o mesmo arquivo antes da assinatura Coding-BR. A assinatura PKCS#7 foi validada e passaram 6 cenários ARM64.

O cabeçalho LLCC do SM8850 substitui o acesso provisório ao contador de bancos. A compilação verifica cinco deslocamentos, incluindo `num_banks` em `0x64`. O tratador de interrupção agora coincide. Seis cenários simulam bancos e erros. O aparelho não expõe BTF do módulo LLCC. O teste comprova os acessos do consumidor EDAC e não determina todos os campos privados do provedor no aparelho.

O SHA-256 do arquivo no NX809J e o Build ID em execução correspondem ao original. A versão recompilada usa o prefixo de kernel em execução e o original usa `6.12.23-maybe-dirty-4k`. As demais opções de `vermagic` coincidem. Os CRCs importados vêm da tabela diagnóstica. O novo arquivo não foi carregado. A aceitação pelo kernel e o funcionamento físico continuam pendentes.

## English

**Offline comparison passed.** All 7/7 functions, 17/17 import CRCs, selected runtime section bytes and relocations match. Two independent builds produced identical unsigned files. The Coding-BR PKCS#7 signature was verified and 6 ARM64 cases passed.

The SM8850 LLCC header replaces the provisional bank-count accessor. Compile-time assertions check five offsets, including `num_banks` at `0x64`. The interrupt handler now matches. Six cases simulate banks and errors. The phone exposes no module BTF for LLCC. This verifies the EDAC consumer accesses, leaving the full private layout of the running provider unmeasured.

The installed file hash and running build ID match the original. The rebuild uses the running kernel release prefix while the original uses `6.12.23-maybe-dirty-4k`. Other vermagic flags match. Import CRCs use the diagnostic symbol table. The rebuilt file was never loaded. Kernel acceptance and hardware functionality remain untested.

## Evidências / Evidence

[Fontes / Sources](../references/linux-qcom-edac/SOURCE.md) · [Código / Code](../drivers/qcom_edac/) · [Referência no aparelho / Device reference](../references/oneplus-sm8850-recovery/device-reference.json) · [Compilação / Build](../tools/build_qcom_edac.sh) · [Reprodução / Reproduction](../references/oneplus-sm8850-recovery/SOURCE.md)

[Auditoria / Audit](../validation/qcom-edac-candidate.json) · [Funções / Functions](../validation/qcom-edac-function-comparison.json) · [Seções / Sections](../validation/qcom-edac-runtime-comparison.json) · [Dependências / Dependencies](../validation/qcom-edac-checks.json) · [Emulação / Emulation](../validation/qcom-edac-irq-emulation.json) · [Repetição / Repeat builds](../validation/qcom-edac-reproducibility.json) · [Certificado / Certificate](../certificates/coding-br-qcom-edac.pem) · [Versão anterior / Previous result](https://github.com/Coding-BR/NX809J-OpenSource-Drivers/blob/1d0926a8b108ab0a0fe7bbfd534e28b151284879/docs/qcom-edac-reconstruction.md)
