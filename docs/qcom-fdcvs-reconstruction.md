# qcom_fdcvs · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qcom-fdcvs-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** As 8/8 funções e os 18/18 CRCs de importação coincidem. As seções e relocações selecionadas coincidem após a normalização de objetos e linhas de alocação. A assinatura PKCS#7 local foi verificada.

O driver expõe os atributos de perfil e intervalo por sysfs e envia comandos ao QMP. Dezenove cenários ARM64 simulados cobrem inicialização, limpeza em falhas, leitura, escrita, limites, intervalo e falha de envio. A falha de envio mantém o perfil ativo anterior e retorna a contagem de bytes, conforme observado no original.

O prefixo de versão de `vermagic` difere. A aceitação da assinatura pelo kernel do aparelho, a comunicação com o firmware e o efeito real sobre o perfil continuam sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-qcom-fdcvs/SOURCE.md) · [Código](../drivers/qcom_fdcvs/) · [Auditoria](../validation/qcom-fdcvs-candidate.json) · [Funções](../validation/qcom-fdcvs-function-comparison.json) · [Seções](../validation/qcom-fdcvs-runtime-comparison.json) · [Emulação](../validation/qcom-fdcvs-emulation.json) · [Certificado](../certificates/coding-br-qcom-fdcvs.pem)

## English

**Offline comparison passed.** All 8/8 functions and 18/18 import CRCs match. Selected sections and relocations match after object and allocation-line normalization. The local PKCS#7 signature was verified.

The driver exposes profile and interval attributes through sysfs and sends commands to QMP. Nineteen simulated ARM64 cases cover initialization, failure cleanup, reads, writes, limits, timing and send failure. On send failure the active profile stays unchanged and the byte count is returned, as observed in the original.

The `vermagic` release prefix differs. Device kernel signature acceptance, firmware communication and actual profile effects remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-qcom-fdcvs/SOURCE.md) · [Code](../drivers/qcom_fdcvs/) · [Audit](../validation/qcom-fdcvs-candidate.json) · [Functions](../validation/qcom-fdcvs-function-comparison.json) · [Sections](../validation/qcom-fdcvs-runtime-comparison.json) · [Emulation](../validation/qcom-fdcvs-emulation.json) · [Certificate](../certificates/coding-br-qcom-fdcvs.pem)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcom_fdcvs.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_qcom_fdcvs.sh
~~~

Use Android Clang 12833971 and Python with pyelftools and Unicorn. The script produces an unsigned candidate. The private signing key remains local.
