# qmi_helpers · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

[Ensaio no aparelho / Device trial](qmi-helpers-device-trial.md)

## Português

**Comparação offline aprovada.** As 21/21 funções, os 38/38 CRCs de importação e as 13/13 exportações coincidem. As seções e relocações selecionadas coincidem após normalização das linhas de alocação. A assinatura PKCS#7 local foi verificada.

O módulo implementa a codificação e a decodificação de mensagens QMI e o transporte de transações. Oito cenários de decodificação simulados cobriram valores de 8, 16 e 32 bits, vetor, campo opcional, tipo desconhecido e cabeçalho truncado.

O código combina a base Linux v6.6 com verificações de limites do fornecedor. A leitura do comprimento usa armazenamento de 32 bits conforme o original. A versão do fornecedor configura um timeout de envio ausente no original, por isso ele foi removido. A concorrência, a comunicação real e a aceitação pelo kernel não foram testadas. Nada foi instalado ou carregado.

[Fontes e adaptações](../references/nx809j-qmi-helpers/SOURCE.md) · [Código](../drivers/qmi-helpers/) · [Auditoria](../validation/qmi-helpers-candidate.json) · [Funções](../validation/qmi-helpers-function-comparison.json) · [Seções](../validation/qmi-helpers-runtime-comparison.json) · [Emulação](../validation/qmi-helpers-emulation.json) · [Certificado](../certificates/coding-br-qmi-helpers.pem)

## English

**Offline comparison passed.** All 21/21 functions, 38/38 import CRCs and 13/13 exports match. Selected sections and relocations match after normalizing allocation line numbers. The local PKCS#7 signature was verified.

The module implements QMI message encoding, decoding and transaction transport. Eight simulated decoding cases covered 8-, 16- and 32-bit values, an array, an optional field, unknown types and a truncated header.

The code combines the Linux v6.6 base with vendor bounds checks. Length decoding uses 32-bit storage as observed in the original. The vendor socket send timeout was removed because it is absent from the original. Concurrency, actual communication and kernel acceptance remain untested. Nothing was installed or loaded.

[Sources and adaptations](../references/nx809j-qmi-helpers/SOURCE.md) · [Code](../drivers/qmi-helpers/) · [Audit](../validation/qmi-helpers-candidate.json) · [Functions](../validation/qmi-helpers-function-comparison.json) · [Sections](../validation/qmi-helpers-runtime-comparison.json) · [Emulation](../validation/qmi-helpers-emulation.json) · [Certificate](../certificates/coding-br-qmi-helpers.pem)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qmi_helpers.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_qmi_helpers.sh
~~~

Use Android Clang 12833971 and Python with pyelftools and Unicorn. The build produces an unsigned candidate. The private signing key remains local.
