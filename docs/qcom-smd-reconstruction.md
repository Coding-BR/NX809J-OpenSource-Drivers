# qcom_smd · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qcom-smd-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** O transporte Qualcomm SMD apresentou 66/66 entradas de versão, 2/2 exportações e 26/26 funções com bytes iguais. As seções e relocações selecionadas coincidem após normalizar um contador de chave lockdep gerado pelo compilador. Seis verificações simuladas cobrem envio com e sem espera e o limite de disponibilidade para poll.

A fonte Linux 6.12.23 recebeu apenas metadados Coding-BR. A assinatura PKCS#7 foi verificada localmente. O prefixo de release de vermagic difere. A comunicação com o processador remoto e a aceitação pelo kernel permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/linux-qcom-smd/SOURCE.md) · [Código](../drivers/qcom_smd/) · [Auditoria](../validation/qcom-smd-candidate.json) · [Funções](../validation/qcom-smd-function-comparison.json) · [Seções](../validation/qcom-smd-runtime-comparison.json) · [Teste](../validation/qcom-smd-host-test.txt) · [Certificado](../certificates/coding-br-qcom-smd.pem).

## English

**Offline candidate.** Qualcomm SMD transport matched 66/66 version entries, 2/2 exports and 26/26 function byte sequences. Selected sections and relocations match after normalizing one compiler-generated lockdep key counter. Six simulated checks cover blocking and nonblocking sends and the poll availability threshold.

Linux 6.12.23 source received Coding-BR metadata only. The PKCS#7 signature was verified locally. The vermagic release prefix differs. Remote processor communication and kernel acceptance remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/linux-qcom-smd/SOURCE.md) · [Code](../drivers/qcom_smd/) · [Audit](../validation/qcom-smd-candidate.json) · [Functions](../validation/qcom-smd-function-comparison.json) · [Sections](../validation/qcom-smd-runtime-comparison.json) · [Test](../validation/qcom-smd-host-test.txt) · [Certificate](../certificates/coding-br-qcom-smd.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcom_smd.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_qcom_pon_smd.sh qcom_smd
~~~
