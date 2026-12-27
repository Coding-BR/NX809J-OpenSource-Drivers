# qcom_voltage_adj · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Validação offline parcial.** O candidato compila e os 24 CRCs de importação e dois CRCs de exportação coincidem. Oito das dez funções têm bytes idênticos. As funções `qvadj_set_next_voltage_overrides` e `qvadj_set_overrides` ainda diferem nas instruções e relocações. O conteúdo de `.init.eh_frame` também difere.

Os 337 cenários simulados passaram, incluindo todos os 256 valores de um byte lido, as 64 combinações válidas dos índices e caminhos de erro. A assinatura PKCS#7 local foi verificada. A comparação estrita continua pendente.

O driver controla ajustes de tensão por regmap e debugfs. Não houve acesso ao registrador físico. A aceitação pelo kernel e o comportamento no aparelho permanecem sem teste. Nenhum módulo foi instalado ou carregado.

[Fontes](../references/nx809j-qcom-voltage-adj/SOURCE.md) · [Código](../drivers/qcom_voltage_adj/) · [Auditoria parcial](../validation/qcom-voltage-adj-candidate.json) · [Revisão estrita](../validation/qcom-voltage-adj-strict-review.json) · [Funções](../validation/qcom-voltage-adj-function-comparison.json) · [Seções](../validation/qcom-voltage-adj-runtime-comparison.json) · [Emulação](../validation/qcom-voltage-adj-emulation.json) · [Certificado](../certificates/coding-br-qcom-voltage-adj.pem)

## English

**Scoped offline validation.** The candidate builds and all 24 import CRCs and two export CRCs match. Eight of ten functions have identical bytes. `qvadj_set_next_voltage_overrides` and `qvadj_set_overrides` still differ in instructions and relocations. The `.init.eh_frame` content also differs.

All 337 simulated cases passed, including all 256 byte values read, the 64 valid index combinations and error paths. The local PKCS#7 signature was verified. Strict comparison remains pending.

The driver controls voltage adjustments through regmap and debugfs. No physical register was accessed. Kernel acceptance and device behavior remain untested. No module was installed or loaded.

[Sources](../references/nx809j-qcom-voltage-adj/SOURCE.md) · [Code](../drivers/qcom_voltage_adj/) · [Scoped audit](../validation/qcom-voltage-adj-candidate.json) · [Strict review](../validation/qcom-voltage-adj-strict-review.json) · [Functions](../validation/qcom-voltage-adj-function-comparison.json) · [Sections](../validation/qcom-voltage-adj-runtime-comparison.json) · [Emulation](../validation/qcom-voltage-adj-emulation.json) · [Certificate](../certificates/coding-br-qcom-voltage-adj.pem)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcom_voltage_adj.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_qcom_voltage_adj.sh
~~~

Use Android Clang 12833971 and Python with pyelftools and Unicorn. The script produces an unsigned local candidate. The private signing key remains local.
