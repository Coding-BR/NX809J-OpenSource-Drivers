# zte_sensor_sensitivity · Fonte NX769J / NX769J source

## Português

A fonte pública do NX769J foi portada para a API Linux 6.12. A candidata preserva a liberação dos números de dispositivo e a limpeza após falhas. As diretivas `#line` nos callbacks reproduzem os números de linha usados nas mensagens de diagnóstico do módulo original.

A compilação ARM64 gerou os 19 CRCs de importação do original a partir das fontes do kernel. A importação adicional `unregister_chrdev_region` permite a limpeza e também tem CRC gerado da fonte. Dos 22 corpos de função comparados, 17 coincidem em bytes. Os 16 callbacks sysfs passaram por 560 cenários emulados sem diferenças nos valores, buffers, estado e operações de mutex modeladas. A emulação ignora a saída de log.

As seções de execução normalizadas e o ciclo de vida ainda divergem. A candidata permanece **parcial**, sem assinatura e sem instalação nesta revisão. Não há comprovação de equivalência integral ou de funcionamento no hardware.

## English

The public NX769J source was ported to the Linux 6.12 API. The candidate retains device-number release and failure cleanup. Callback `#line` directives reproduce diagnostic message line numbers from the stock module.

The ARM64 build generated all 19 stock import CRCs from kernel source. The additional `unregister_chrdev_region` import supports cleanup and also has a source-generated CRC. Of 22 function bodies compared, 17 match in raw bytes. The 16 sysfs callbacks passed 560 emulated cases with no differences in modeled return values, buffers, state or mutex operations. Log output is ignored by the emulator.

Normalized runtime sections and lifecycle behavior still differ. This candidate remains **partial**, unsigned and uninstalled in this review. Full equivalence and hardware operation remain unverified.

## Evidências / Evidence

- [Fonte portada / Ported source](../variants/nx769j-reference/zte_sensor_sensitivity/)
- [Origem e alterações / Origin and changes](../references/nx809j-zte-sensor-sensitivity-nx769j/)
- [Configuração / Configuration](../references/nx809j-zte-sensor-sensitivity-nx769j-diagnostic/)
- [Relatório / Report](../validation/zte-sensor-sensitivity-nx769j/report.json) · [Funções / Functions](../validation/zte-sensor-sensitivity-nx769j/functions.json) · [Runtime](../validation/zte-sensor-sensitivity-nx769j/runtime.json) · [Emulação / Emulation](../validation/zte-sensor-sensitivity-nx769j/emulation.json)

~~~sh
"$TEST_PYTHON" tools/build_source_diagnostic.py --module zte_sensor_sensitivity \
  --reference nx809j-zte-sensor-sensitivity-nx769j-diagnostic \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock "$VENDOR_DLKM/zte_sensor_sensitivity.ko" --test-python "$TEST_PYTHON" \
  --output /tmp/zte-sensor-nx769j-review
~~~

A pasta de saída deve ser nova. / The output directory must be new.
