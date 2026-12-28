# qti_dynamic_hw_trip · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qti-dynamic-hw-trip-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** As 6/6 funções, os 16/16 CRCs de importação, os bytes das seções de execução verificadas e as relocações coincidem. Duas compilações independentes produziram o mesmo arquivo antes da assinatura Coding-BR. A assinatura PKCS#7 foi validada e passaram 18 cenários ARM64.

A inicialização agora lê o identificador do cluster pelo objeto do dispositivo e usa o cabeçalho SCMI do fornecedor. Isso corrige a sexta função, os destinos das relocações e os dois provedores que faltavam. A dependência antecipada de `qcom_scmi_client` também coincide. Os testes simulam SCMI, falhas de inicialização, registro de zona e acesso a limites. Nenhum limite térmico real foi alterado.

O SHA-256 do arquivo no NX809J e o Build ID em execução correspondem ao original. A versão recompilada usa o prefixo de kernel em execução e o original usa `6.12.23-maybe-dirty-4k`. As demais opções de `vermagic` coincidem. Os CRCs importados vêm da tabela diagnóstica. O novo arquivo não foi carregado. A aceitação pelo kernel e o funcionamento físico continuam pendentes.

## English

**Offline comparison passed.** All 6/6 functions, 16/16 import CRCs, selected runtime section bytes and relocations match. Two independent builds produced identical unsigned files. The Coding-BR PKCS#7 signature was verified and 18 ARM64 cases passed.

Probe now reads the cluster ID from device data and uses the vendor SCMI header. This resolves the sixth function, relocation targets and both missing providers. The soft dependency on `qcom_scmi_client` matches as well. Tests simulate SCMI, initialization errors, zone registration and thresholds. No physical threshold was changed.

The installed file hash and running build ID match the original. The rebuild uses the running kernel release prefix while the original uses `6.12.23-maybe-dirty-4k`. Other vermagic flags match. Import CRCs use the diagnostic symbol table. The rebuilt file was never loaded. Kernel acceptance and hardware functionality remain untested.

## Evidências / Evidence

[Fontes / Sources](../references/nx809j-qti-dynamic-hw-trip/SOURCE.md) · [Código / Code](../drivers/qti_dynamic_hw_trip/) · [Referência no aparelho / Device reference](../references/oneplus-sm8850-recovery/device-reference.json) · [Compilação / Build](../tools/build_qti_dynamic_hw_trip.sh) · [Reprodução / Reproduction](../references/oneplus-sm8850-recovery/SOURCE.md)

[Auditoria / Audit](../validation/qti-dynamic-hw-trip-candidate.json) · [Funções / Functions](../validation/qti-dynamic-hw-trip-function-comparison.json) · [Seções / Sections](../validation/qti-dynamic-hw-trip-runtime-comparison.json) · [Dependências / Dependencies](../validation/qti-dynamic-hw-trip-checks.json) · [Emulação / Emulation](../validation/qti-dynamic-hw-trip-emulation.json) · [Repetição / Repeat builds](../validation/qti-dynamic-hw-trip-reproducibility.json) · [Certificado / Certificate](../certificates/coding-br-qti-dynamic-hw-trip.pem) · [Versão anterior / Previous result](https://github.com/Coding-BR/NX809J-OpenSource-Drivers/blob/1d0926a8b108ab0a0fe7bbfd534e28b151284879/docs/qti-dynamic-hw-trip-reconstruction.md)
