# msm_show_resume_irq · CRCs de fonte / Source CRCs

## Português

A [candidata existente](../drivers/msm_show_resume_irq/) compilou para ARM64 com os 41 CRCs originais e seis adicionais gerados das fontes do kernel. O CRC de `tracepoint_srcu` saiu de `kernel/tracepoint.c` como `0x3093feed`, igual à sondagem local anterior. Esse símbolo é adicional e não consta entre as importações originais do módulo.

Os 906 cenários emulados de sinais, Binder e GIC passaram. Os 12 casos de ciclo de vida da candidata também passaram. A comparação de runtime normalizado diverge. A limpeza e o tratamento de falhas diferem deliberadamente do original. A entrega real dos hooks, a concorrência, os eventos e o MMIO físico continuam sem teste.

Não houve instalação, assinatura ou acesso ao aparelho nesta revisão. A aceitação pelo kernel do aparelho permanece sem validação.

## English

The [existing candidate](../drivers/msm_show_resume_irq/) built for ARM64 with all 41 original CRCs and six additional CRCs generated from kernel sources. `kernel/tracepoint.c` generated `tracepoint_srcu` as `0x3093feed`, matching the earlier local type probe. This is an additional import absent from the stock module.

All 906 emulated signal, Binder and GIC scenarios passed. The 12 candidate lifecycle cases passed. Normalized runtime differs. Cleanup and failure handling deliberately differ from stock. Real hook delivery, concurrency, events and physical MMIO remain untested.

This review did not install, sign or access the phone. Kernel acceptance on the device remains unverified.

[Relatório / Report](../validation/msm-show-resume-source-abi-candidate.json) · [CRCs](../validation/msm-show-resume-source-abi-versions.json) · [Emulação / Emulation](../validation/msm-show-resume-source-abi-emulation.json) · [Ciclo de vida / Lifecycle](../validation/msm-show-resume-source-abi-lifecycle.json) · [Runtime](../validation/msm-show-resume-source-abi-runtime.json) · [Metadados / Metadata](../validation/msm-show-resume-source-abi-metadata.json) · [Fontes / Sources](../references/nx809j-msm-show-resume-source-abi/)

## Reproduzir / Reproduce

~~~sh
"$TEST_PYTHON" tools/build_source_diagnostic.py --module msm_show_resume_irq \
  --reference nx809j-msm-show-resume-source-abi \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock "$VENDOR_DLKM/msm_show_resume_irq.ko" --test-python "$TEST_PYTHON" \
  --output /tmp/msm-show-resume-source-review
KO=/tmp/msm-show-resume-source-review/module/msm_show_resume_irq.ko
"$TEST_PYTHON" tools/test_msm_show_resume_irq.py --stock "$VENDOR_DLKM/msm_show_resume_irq.ko" --candidate "$KO"
"$TEST_PYTHON" tools/test_msm_show_resume_irq_lifecycle.py --candidate "$KO"
~~~

Use uma pasta de saída nova. / Use a new output directory.
