# qcom_pil_info · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qcom-pil-info-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** As 5/5 funções coincidem em bytes, os 17/17 CRCs de importação e as duas exportações com seus CRCs coincidem. As seções de código e dados e as relocações comparadas coincidem. A ordem das strings na seção de constantes difere. O auditor conferiu a mesma coleção de strings, incluindo repetições, e os destinos das relocações por conteúdo. A assinatura PKCS#7 local foi verificada.

A fonte Linux foi adaptada à consulta de timeout e ao mapeamento observados no original. O código reproduz a escrita de até 19 bytes antes de gravar os campos do registro de 20 bytes. O valor mágico e os endereços vêm da análise do módulo original. O contrato do firmware e a árvore de dispositivos não foram verificados no aparelho. O prefixo de versão de `vermagic` difere. Nenhum módulo foi instalado ou carregado. A aceitação pelo kernel e a operação física continuam sem teste.

[Fontes](../references/nx809j-qcom-pil-info/SOURCE.md) · [Código](../drivers/qcom_pil_info/) · [Auditoria](../validation/qcom-pil-info-candidate.json) · [Funções](../validation/qcom-pil-info-function-comparison.json) · [Seções](../validation/qcom-pil-info-runtime-comparison.json) · [Certificado](../certificates/coding-br-qcom-pil-info.pem)

## English

**Offline comparison passed.** All 5/5 functions match byte for byte, all 17/17 import CRCs match, and both exports and their CRCs match. Compared code and data sections and relocations match. The order of strings in the constant section differs. The auditor checked the same string collection including duplicates and relocation targets by content. The local PKCS#7 signature was verified.

The Linux source was adapted for the timeout query and mapping observed in stock. The code reproduces a write of up to 19 bytes before writing the fields of the 20-byte record. The magic value and mapping names came from stock module analysis. The firmware contract and device tree remain unverified on the phone. The `vermagic` release prefix differs. No module was installed or loaded. Kernel acceptance and physical operation remain untested.

[Sources](../references/nx809j-qcom-pil-info/SOURCE.md) · [Code](../drivers/qcom_pil_info/) · [Audit](../validation/qcom-pil-info-candidate.json) · [Functions](../validation/qcom-pil-info-function-comparison.json) · [Sections](../validation/qcom-pil-info-runtime-comparison.json) · [Certificate](../certificates/coding-br-qcom-pil-info.pem)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcom_pil_info.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_qcom_pil_info.sh
~~~

Use Android Clang 12833971 and Python with pyelftools. The build produces an unsigned candidate. The audit requires a locally signed copy and its certificate. The private key remains local.
