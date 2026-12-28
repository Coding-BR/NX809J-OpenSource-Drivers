# qti_thermal_vendor_hooks · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qti-thermal-vendor-hooks-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** As 3/3 funções, os 5/5 CRCs de importação e as seções e relocações comparadas coincidem. Não há exportações. A assinatura PKCS#7 local foi verificada. Seis cenários emulados cobriram a escrita do indicador de despertar, o registro do hook com sucesso e falha e o cancelamento do registro.

O callback define o indicador de despertar térmico como verdadeiro. O código preserva o retorno de sucesso da inicialização mesmo quando o registro falha, comportamento observado no original. Nesse caso, o erro é registrado no log e o hook pode não estar ativo. A aceitação pelo kernel e o comportamento térmico físico permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-qti-thermal-vendor-hooks/SOURCE.md) · [Código](../drivers/qti_thermal_vendor_hooks/) · [Auditoria](../validation/qti-thermal-vendor-hooks-candidate.json) · [Funções](../validation/qti-thermal-vendor-hooks-function-comparison.json) · [Seções](../validation/qti-thermal-vendor-hooks-runtime-comparison.json) · [Emulação](../validation/qti-thermal-vendor-hooks-emulation.json) · [Certificado](../certificates/coding-br-qti-thermal-vendor-hooks.pem)

## English

**Offline comparison passed.** All 3/3 functions, 5/5 import CRCs and compared sections and relocations match. There are no exports. The local PKCS#7 signature was verified. Six emulated cases covered the wake flag, successful and failed hook registration and unregistration.

The callback sets the thermal wake flag to true. Initialization retains the stock success return even if registration fails. In that case the error is logged and the hook may be inactive. Kernel acceptance and physical thermal behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-qti-thermal-vendor-hooks/SOURCE.md) · [Code](../drivers/qti_thermal_vendor_hooks/) · [Audit](../validation/qti-thermal-vendor-hooks-candidate.json) · [Functions](../validation/qti-thermal-vendor-hooks-function-comparison.json) · [Sections](../validation/qti-thermal-vendor-hooks-runtime-comparison.json) · [Emulation](../validation/qti-thermal-vendor-hooks-emulation.json) · [Certificate](../certificates/coding-br-qti-thermal-vendor-hooks.pem)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qti_thermal_vendor_hooks.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_qti_thermal_vendor_hooks.sh
~~~

Use Android Clang 12833971 and Python with pyelftools and Unicorn. The build produces an unsigned candidate. The private signing key remains local.
