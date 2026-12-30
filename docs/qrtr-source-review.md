# QRTR · revisão inicial offline / initial offline review

A fonte GPL do diretório `net/qrtr` do kernel preparado foi copiada para uma variante de revisão. Os hashes e caminhos de origem estão no [manifesto](../references/nx809j-qrtr-source-review/sources.json). O Kbuild gerou o objeto ARM64 `qrtr.o`. A etapa de módulo falhou pela ausência de `Module.symvers` no diretório de saída usado.

A [comparação](../validation/qrtr-source-review/report.json) encontrou 54 nomes de função compartilhados, 27 coincidências brutas e 28 com chamadas internas normalizadas. As contagens incluem funções de rastreamento geradas. Os [detalhes](../validation/qrtr-source-review/functions.json) registram chamadas externas. O módulo permanece parcial e sem validação de CRCs, carregamento ou hardware.

The GPL source from the prepared kernel was copied into a review variant. ARM64 object compilation succeeded. Module linking stopped because the output directory lacked `Module.symvers`. The comparison found 54 shared function names, 27 raw matches and 28 with internal calls normalized. Counts include generated tracing functions. CRCs, loading and hardware remain unverified.

To reproduce, copy the variant files into a fresh directory and run the prepared kernel Kbuild with `M=/path/to/fresh-directory`, `ARCH=arm64` and `LLVM=1`, targeting `qrtr.o`. Compare the object with the stock module using `tools/compare_ledtrig_functions.py` and the prepared Python environment. No device installation was performed.
