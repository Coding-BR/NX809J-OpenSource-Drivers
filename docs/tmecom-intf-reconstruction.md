# tmecom-intf_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](tmecom-intf-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline.** As 8/8 funções, os 27/27 CRCs de importação e os 2/2 CRCs de exportação coincidem. As seções e relocações normalizadas e as classes de exportação também coincidem. A assinatura PKCS#7 local foi verificada. Duas compilações independentes produziram arquivos idênticos.

A compilação usa a tabela diagnóstica para os CRCs importados. O prefixo de versão do kernel em `vermagic` difere do original.

O módulo encaminha solicitações ao firmware TME por QMP e oferece uma função para obter logs. Os 17 cenários ARM64 simulados cobrem validação de entrada, envio, resposta, tempo limite e falhas de alocação. Os serviços do kernel e o firmware foram simulados. A aceitação pelo kernel e a comunicação com o firmware real continuam sem teste. Nenhum módulo foi instalado ou carregado no aparelho.

[Fontes](../references/nx809j-tmecom-intf/SOURCE.md) · [Código](../drivers/tmecom_intf_dlkm/) · [Auditoria](../validation/tmecom-intf-candidate.json) · [Funções](../validation/tmecom-intf-function-comparison.json) · [Seções](../validation/tmecom-intf-runtime-comparison.json) · [Exportações](../validation/tmecom-intf-export-classes.json) · [Emulação](../validation/tmecom-intf-emulation.json) · [Reprodução](../validation/tmecom-intf-reproducibility.json) · [Certificado](../certificates/coding-br-tmecom-intf.pem)

## English

**Offline match.** All 8 functions, 27 import CRCs and 2 export CRCs match. Normalized sections, relocations and export classes also match. The local PKCS#7 signature was verified. Two independent builds produced identical files.

The build uses the diagnostic symbol table for import CRCs. The kernel release prefix in `vermagic` differs from stock.

The module forwards requests to TME firmware through QMP and provides a log retrieval function. The 17 simulated ARM64 cases cover input validation, sending, responses, timeout and allocation failures. Kernel services and firmware were simulated. Kernel acceptance and communication with real firmware remain untested. No module was installed or loaded on the device.

[Sources](../references/nx809j-tmecom-intf/SOURCE.md) · [Code](../drivers/tmecom_intf_dlkm/) · [Audit](../validation/tmecom-intf-candidate.json) · [Functions](../validation/tmecom-intf-function-comparison.json) · [Sections](../validation/tmecom-intf-runtime-comparison.json) · [Exports](../validation/tmecom-intf-export-classes.json) · [Emulation](../validation/tmecom-intf-emulation.json) · [Reproduction](../validation/tmecom-intf-reproducibility.json) · [Certificate](../certificates/coding-br-tmecom-intf.pem)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/tmecom-intf_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_tmecom_intf.sh
~~~

Android Clang 12833971, pyelftools e Unicorn / Android Clang 12833971, pyelftools and Unicorn.
