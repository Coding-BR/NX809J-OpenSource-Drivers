# sysmon_subsystem_stats · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](sysmon-subsystem-stats-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada, com revisão de ABI pendente.** O módulo expõe estatísticas de subsistemas DSP por debugfs, procfs e ioctl. As 20/20 funções têm bytes idênticos ao original. Os 28/28 CRCs de importação, 7/7 exportações e as seções e relocações normalizadas coincidem. A assinatura local Coding-BR PKCS#7 foi verificada. Treze verificações de formato passaram no computador.

A base Qualcomm foi adaptada a partir da desmontagem do original para reproduzir os caminhos procfs da ZTE e as verificações de inicialização. O CRC de `qcom_smem_get` coincide. A propriedade do provedor `smem` foi inferida das dependências e o binário original ainda precisa ser localizado.

O caminho reconstruído de falha na criação de procfs retorna imediatamente com erro, como observado no binário. A limpeza desse caminho merece revisão antes de qualquer uso. A compilação usou uma tabela diagnóstica de símbolos. O prefixo de release de `vermagic` difere e o BTF não foi gerado por falta de `vmlinux`. A aceitação pelo kernel e a operação no aparelho seguem sem teste. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-sysmon-subsystem-stats/SOURCE.md) · [Código](../drivers/sysmon_subsystem_stats/) · [Auditoria](../validation/sysmon-subsystem-stats-candidate.json) · [Funções](../validation/sysmon-subsystem-stats-function-comparison.json) · [Seções](../validation/sysmon-subsystem-stats-runtime-comparison.json) · [Certificado](../certificates/coding-br-sysmon-subsystem-stats.pem)

## English

**Offline comparison passed, with ABI review pending.** The module exposes DSP subsystem statistics through debugfs, procfs and ioctl. All 20 functions have identical bytes to the original. All 28 import CRCs, 7 exports, and normalized sections and relocations match. The local Coding-BR PKCS#7 signature was verified. Thirteen host layout checks passed.

The Qualcomm base was adapted using original module disassembly to reproduce ZTE procfs paths and initialization checks. The `qcom_smem_get` CRC matches. Ownership by the `smem` provider was inferred from dependencies and its original binary remains to be located.

The reconstructed procfs creation failure path returns immediately with an error, as observed in the binary. Its cleanup deserves review before use. The build used a diagnostic symbol table. The `vermagic` release prefix differs and BTF was not generated because `vmlinux` was unavailable. Kernel acceptance and device operation remain untested. Nothing was installed or written to the device.

[Sources](../references/nx809j-sysmon-subsystem-stats/SOURCE.md) · [Code](../drivers/sysmon_subsystem_stats/) · [Audit](../validation/sysmon-subsystem-stats-candidate.json) · [Functions](../validation/sysmon-subsystem-stats-function-comparison.json) · [Sections](../validation/sysmon-subsystem-stats-runtime-comparison.json) · [Certificate](../certificates/coding-br-sysmon-subsystem-stats.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/sysmon_subsystem_stats.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_sysmon_subsystem_stats.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-sysmon-subsystem-stats-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
