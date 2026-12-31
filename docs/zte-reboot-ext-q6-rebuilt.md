# zte_reboot_ext com Q6V5 reconstruído / Rebuilt Q6V5

## Português

A candidata usa o [Q6V5 com ZLOG reconstruído](qcom-q6v5-zlog-rebuilt.md). O CRC de `get_ss_panic_buf_byte` vem da exportação compilada do Q6V5, sem ponte de metadados. Os outros 31 CRCs de importação foram gerados do kernel. Os 32 imports coincidem com o original.

A emulação passou em 4.453 cenários com serviços simulados. Oito de 14 funções coincidem em bytes e chamadas externas diretas. O runtime normalizado diverge. O Q6V5 continua parcial e seus outros provedores ainda usam metadados diagnósticos. Não houve assinatura, instalação ou teste físico.

## English

The candidate uses [Q6V5 with rebuilt ZLOG](qcom-q6v5-zlog-rebuilt.md). The `get_ss_panic_buf_byte` CRC comes from the compiled Q6V5 export without a metadata bridge. The other 31 import CRCs were generated from kernel source. All 32 imports match stock.

Emulation passed 4,453 scenarios with modeled services. Eight of 14 functions match in raw bytes and direct external calls. Normalized runtime differs. Q6V5 remains partial and its other providers still use diagnostic metadata. No signing, installation or physical test occurred.

[Relatório / Report](../validation/zte-reboot-ext-q6-rebuilt-candidate.json) · [Emulação / Emulation](../validation/zte-reboot-ext-q6-rebuilt-emulation.json) · [Runtime](../validation/zte-reboot-ext-q6-rebuilt-runtime.json) · [CRCs](../validation/zte-reboot-ext-q6-rebuilt-versions.json)

## Reproduzir / Reproduce

~~~sh
"$TEST_PYTHON" tools/build_zte_reboot_ext_source_abi.py --rebuilt-q6 \
  --boot-manifest "$BOOT_MANIFEST" --kernel-source "$KERNEL_SOURCE" \
  --kernel-out "$KERNEL_OUT" --stock-dir "$VENDOR_BOOT" \
  --test-python "$TEST_PYTHON" --output /tmp/zte-reboot-q6-review
"$TEST_PYTHON" tools/test_zte_reboot_ext_emulation.py \
  --stock "$VENDOR_BOOT/zte_reboot_ext.ko" \
  --candidate /tmp/zte-reboot-q6-review/module/zte_reboot_ext.ko
~~~

Use uma pasta de saída nova. / Use a new output directory.


## Cobertura adicional de formatos / Additional format coverage

A [auditoria ARM64](../validation/zte-reboot-ext-format-grammar.json) comparou 41.284 entradas de formato e 10.000 casos de escrita limitada no buffer. Não houve diferenças nos retornos e bytes observados. Os casos incluem formatos válidos e incompletos, índices nulos, limites e entradas aleatórias com sementes fixas. O runtime do módulo completo continua divergente. Não houve instalação.

The [ARM64 audit](../validation/zte-reboot-ext-format-grammar.json) compared 41,284 format inputs and 10,000 bounded buffer cases. No differences were observed in return values or bytes. Cases include valid and incomplete formats, null index pointers, bounds and seeded random inputs. Full module runtime still differs. No installation occurred.

~~~sh
"$TEST_PYTHON" tools/audit_zte_reboot_format_grammar.py \
  --stock "$STOCK_DIR/zte_reboot_ext.ko" \
  --candidate /path/zte-reboot-q6-review/module/zte_reboot_ext.ko
~~~

## Limites de ponteiros NVMEM / NVMEM pointer boundaries

A [comparação adicional](../validation/zte-reboot-ext-nvmem-boundaries.json) passou em 4.096 combinações de ponteiros, incluindo os limites de `IS_ERR`, e 512 casos com bytes e ponteiros variados. Escritas e mensagens foram simuladas. A normalização de destinos de desvios diretos identifica 9 de 14 funções coincidentes, incluindo `zte_reboot_ext_panic`. Oito coincidem em bytes brutos. As outras cinco ainda exigem análise e a candidata evita desregistrar um kretprobe que falhou ao registrar. Isso não comprova equivalência do módulo completo.

The additional comparison passed 4,096 pointer combinations, including `IS_ERR` boundaries, and 512 cases with varied bytes and pointers. Writes and logs were simulated. Direct branch target normalization matches 9 of 14 functions, including `zte_reboot_ext_panic`. Eight match in raw bytes. Five still need review, and the candidate avoids unregistering a failed kretprobe. Whole-module equivalence remains unproven.

~~~sh
"$TEST_PYTHON" tools/audit_zte_reboot_nvmem_boundaries.py \
  --stock "$STOCK_DIR/zte_reboot_ext.ko" \
  --candidate /path/zte-reboot-q6-review/module/zte_reboot_ext.ko
~~~
