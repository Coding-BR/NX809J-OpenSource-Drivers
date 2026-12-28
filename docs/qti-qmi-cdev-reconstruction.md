# qti_qmi_cdev · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qti-qmi-cdev-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** As 13/13 funções e os 37/37 CRCs de importação coincidem. As relocações e seções comparadas coincidem após normalização. Os objetos de dados foram comparados por nome e o preenchimento BSS foi verificado como zero. A assinatura PKCS#7 local foi verificada.

O driver encaminha estados de refrigeração ao serviço QMI. Onze cenários simulados cobriram leitura de limites e estado, parâmetros inválidos, estado repetido, serviço desconectado e sucesso ou falha de envio. O estado solicitado é armazenado mesmo quando o envio falha, conforme o original.

O candidato usa o cabeçalho QMI público do fornecedor para reproduzir o tamanho da transação. As duas entradas adicionais de dispositivos foram recuperadas da tabela do binário original. Não houve teste de comunicação com o modem, refrigeração física ou aceitação pelo kernel. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-qti-qmi-cdev/SOURCE.md) · [Código](../drivers/qti-qmi-cdev/) · [Auditoria](../validation/qti-qmi-cdev-candidate.json) · [Funções](../validation/qti-qmi-cdev-function-comparison.json) · [Seções](../validation/qti-qmi-cdev-runtime-comparison.json) · [Emulação](../validation/qti-qmi-cdev-emulation.json) · [Certificado](../certificates/coding-br-qti-qmi-cdev.pem)

## English

**Offline comparison passed.** All 13/13 functions and 37/37 import CRCs match. Compared relocations and sections match after normalization. Data objects were compared by name and BSS padding was checked as zero. The local PKCS#7 signature was verified.

The driver forwards cooling states to the QMI service. Eleven simulated cases covered reading limits and state, invalid inputs, repeated state, disconnected service and successful or failed sends. The requested state is stored even if sending fails, as in the original.

The candidate uses the public vendor QMI header to reproduce the transaction size. Two additional device entries were recovered from the original binary table. Modem communication, physical cooling and kernel acceptance remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-qti-qmi-cdev/SOURCE.md) · [Code](../drivers/qti-qmi-cdev/) · [Audit](../validation/qti-qmi-cdev-candidate.json) · [Functions](../validation/qti-qmi-cdev-function-comparison.json) · [Sections](../validation/qti-qmi-cdev-runtime-comparison.json) · [Emulation](../validation/qti-qmi-cdev-emulation.json) · [Certificate](../certificates/coding-br-qti-qmi-cdev.pem)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qti_qmi_cdev.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_qti_qmi_cdev.sh
~~~

Use Android Clang 12833971 and Python with pyelftools and Unicorn. The build produces an unsigned candidate. The private signing key remains local.
