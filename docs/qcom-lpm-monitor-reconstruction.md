# qcom_lpm_monitor · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qcom-lpm-monitor-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada, com revisão pendente.** O módulo recebe estatísticas de baixa energia via QMI e expõe dados de clocks. As 10/10 funções, 34/34 CRCs de importação, 1/1 exportação e seções e relocações normalizadas coincidem. A assinatura local Coding-BR PKCS#7 foi verificada. Seis verificações de cópia de estatísticas passaram no computador.

A dependência qmi_helpers e os CRCs dos símbolos importados foram comparados com o provedor original. O código usa a contagem recebida para percorrer arrays e passa nomes recebidos como formato de snprintf. Esses caminhos exigem revisão de limites e de formatos antes de uso com hardware. O prefixo de release de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e o funcionamento com ADSP seguem sem teste. Nada foi instalado ou gravado no aparelho.

[Fontes](../references/nx809j-qcom-lpm-monitor/SOURCE.md) · [Código](../drivers/qcom_lpm_monitor/) · [Auditoria](../validation/qcom-lpm-monitor-candidate.json) · [Funções](../validation/qcom-lpm-monitor-function-comparison.json) · [Provedor](../validation/qcom-lpm-monitor-provider-abi.json) · [Certificado](../certificates/coding-br-qcom-lpm-monitor.pem)

## English

**Offline comparison passed, with review pending.** The module receives low-power statistics over QMI and exposes clock data. All 10 functions, 34 import CRCs, 1 export, and normalized sections and relocations match. The local Coding-BR PKCS#7 signature was verified. Six statistics-copy checks passed on the host.

The qmi_helpers dependency and imported symbol CRCs were compared with the original provider. The source uses received counts to traverse arrays and passes received names as snprintf formats. Bounds and format handling require review before hardware use. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and ADSP operation remain untested. Nothing was installed or written to the device.

[Sources](../references/nx809j-qcom-lpm-monitor/SOURCE.md) · [Code](../drivers/qcom_lpm_monitor/) · [Audit](../validation/qcom-lpm-monitor-candidate.json) · [Functions](../validation/qcom-lpm-monitor-function-comparison.json) · [Provider](../validation/qcom-lpm-monitor-provider-abi.json) · [Certificate](../certificates/coding-br-qcom-lpm-monitor.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcom_lpm_monitor.ko QMI_PROVIDER=/path/qmi_helpers.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_qcom_lpm_monitor.sh
~~~

Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools and a host C compiler are required. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-qcom-lpm-monitor-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
