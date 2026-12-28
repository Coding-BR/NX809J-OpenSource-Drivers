# CoreSight TMC · Fontes / Sources

A árvore principal vem da revisão fixa [Qualcomm/OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/tree/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/hwtracing/coresight). Os caminhos, licenças, revisões e hashes de cada arquivo estão em [sources.json](sources.json).

O contador foi ajustado pelo [patch](byte-counter.patch). A espera interrompível e a redução do contador seguem os trechos da [revisão OnePlus SM8650](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8650/blob/e39bf7032e38c547d588372a11a5dd55eb714860/drivers/hwtracing/coresight/coresight-byte-cntr.c). O código ARM64 resultante foi comparado com o módulo original NX809J. O cabeçalho público CoreSight da árvore SM8850 é usado na compilação isolada para reproduzir os tipos exportados pelo módulo.

The pinned SM8850 tree supplies the files. The SM8650 counter code is a reference for the two behavioral changes in the patch. The per-file source and local hashes are in the manifest. The public CoreSight header is included explicitly for this isolated build to reproduce the target's exported types.

The [Linux 6.12 CoreSight documentation](https://docs.kernel.org/6.12/trace/coresight/coresight.html) was consulted for the tracing architecture. It does not supply the Qualcomm extensions.
