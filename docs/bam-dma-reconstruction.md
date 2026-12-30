# BAM DMA · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Correspondência offline com a fonte OnePlus.** O código principal usa a fonte original da revisão fixada do OnePlus SM8850. A comparação com o módulo original do NX809J encontrou 33/33 funções com bytes brutos idênticos, runtime normalizado coincidente e 82/82 CRCs de importação iguais. Os CRCs vêm de 79 símbolos de objetos do kernel e três exportações do provedor `qcom_ipc_logging` compilado de fonte e comparado offline.

Duas compilações em diretórios novos produziram o mesmo SHA-256. A emulação ARM64 comparou 5.088 cenários com energia, registradores, logs e travas simulados, sem diferenças inesperadas. O teste cobre configuração, pausa, retomada, falhas de liberação e início e interrupções sem canais. Transferências físicas, concorrência e liberação ou início bem-sucedidos com descritores pendentes seguem sem teste.

O candidato desta rodada não foi assinado nem instalado. O [ensaio histórico no aparelho](bam_dma-device-trial.md) utilizou outro candidato. A correspondência offline não comprova operação integral no aparelho.

A [variante opcional de energia](../references/nx809j-bam-dma/runtime-pm.patch) substitui cinco chamadas de `pm_runtime_get_sync` por `pm_runtime_resume_and_get`. Essa alteração equilibra a referência quando a retomada falha e muda o comportamento observado em 2.112 cenários simulados. Ela não é a variante de correspondência com o original.

## English

**Offline match with the OnePlus source.** The main code uses the pinned OnePlus SM8850 source. Comparison with the NX809J stock module found 33/33 identical raw function bodies, matching normalized runtime and 82/82 matching import CRCs. The CRCs cover 79 kernel object symbols and three exports from the source-built, offline-matched `qcom_ipc_logging` provider.

Two builds in fresh directories produced the same SHA-256. ARM64 emulation compared 5,088 scenarios with mocked power management, registers, logging and locks, with no unexpected differences. Coverage includes configuration, pause, resume, failed free and start, and interrupts without channels. Physical transfers, concurrency, and successful free or start with pending descriptors remain untested.

The candidate from this round was neither signed nor installed. The [historical device trial](bam_dma-device-trial.md) used a different candidate. The offline match does not establish complete device operation.

The [optional power-management variant](../references/nx809j-bam-dma/runtime-pm.patch) replaces five `pm_runtime_get_sync` calls with `pm_runtime_resume_and_get`. It balances the reference on failed resumes and changes behavior in 2,112 simulated scenarios. It is outside the stock-matching variant.

## Evidências / Evidence

[Fontes / Sources](../references/nx809j-bam-dma/SOURCE.md) · [CRCs de fontes / Source CRCs](../validation/bam-dma-source-crc-abis.json) · [Funções / Functions](../validation/bam-dma-upstream-raw-functions.json) · [Runtime](../validation/bam-dma-upstream-runtime.json) · [Versões / Versions](../validation/bam-dma-upstream-versions.json) · [Emulação / Emulation](../validation/bam-dma-upstream-arm64.json) · [Reprodutibilidade / Reproducibility](../validation/bam-dma-upstream-reproducibility.json) · [Variante opcional / Optional variant](../validation/bam-dma-balanced-pm-review.json)

## Reproduzir / Reproduce

Prepare um diretório de saída Kbuild gravável para a compilação incremental dos objetos. O script pode atualizar arquivos gerados nesse diretório. / Prepare a writable Kbuild output directory for incremental object compilation. The script may update generated files there.

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build STOCK=/path/bam_dma.ko \
IPC_PROVIDER=/path/source-built/qcom_ipc_logging.ko OUT=/path/new-crc-output \
bash tools/build_bam_dma_source_crcs.sh

KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/bam_dma.ko OUT=/path/new-module-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_bam_dma.sh
~~~

Requer Clang Android 19 r536225, uma saída Kbuild ARM64 preparada, pyelftools, Unicorn e compilador C local. `BAM_PM_MODE=balanced` gera a variante opcional. O módulo produzido não tem assinatura. / Requires Android Clang 19 r536225, prepared ARM64 Kbuild output, pyelftools, Unicorn and a host C compiler. `BAM_PM_MODE=balanced` builds the optional variant. The output module is unsigned.

A [tentativa anterior](../validation/bam-dma-strict-attempt.json) registrou 15/33 funções idênticas com a alteração de energia. / The previous attempt recorded 15/33 identical functions with the power-management change.
