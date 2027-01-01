# BAM DMA · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Comparação com o módulo em uso.** A [coleta de leitura](../validation/bam-dma-descriptor-20270101/live-identity.json) confirmou o SHA-256 do módulo assinado e o Build ID do ensaio anterior em execução. A [comparação offline](../validation/bam-dma-descriptor-20270101/previous-equivalence.json) com o conteúdo desse módulo encontrou 33/33 funções brutas, 27/27 prefixos KCFI, versões e seções de execução coincidentes. A nova compilação tem `vermagic` e Build ID diferentes e está sem assinatura. Não foi instalada. A identidade em execução não comprova transferências físicas.

**Filas pendentes.** [360 cenários](../validation/bam-dma-descriptor-20270101/issue.json) verificaram a movimentação de filas e o início da operação. Foram observados 72 casos vazios, 96 com FIFO ocupado, 64 com falha de energia simulada e 128 inícios. A execução concorrente continua sem teste.

**Alocação e preparação.** A comparação ARM64 passou em 48 cenários de alocação de canais e 960 de preparação de listas scatter/gather. Houve 288 preparações bem-sucedidas e 144 transferências divididas em blocos. O teste verifica os descritores gerados, os callbacks e a lista de alocação, com 9 constantes de layout conferidas. Os 27 prefixos KCFI identificáveis coincidem. [KCFI](../validation/bam-dma-descriptor-20270101/kcfi.json). A passagem de DMA pelo hardware segue pendente. [Resultados](../validation/bam-dma-descriptor-20270101/prep.json).

**Revisão ampliada de descritores.** Duas compilações independentes produziram o mesmo módulo (`ddeec625…`). A comparação ARM64 passou em 5.088 cenários de controle e interrupção e em mais 4.992 cenários de início e liberação. Os últimos incluem 32 liberações normais, 32 remotas, 64 tentativas de liberar canal ocupado, 192 retornos ao início do FIFO e 608 casos de descritor parcial. Foram conferidas 59 constantes de layout compiladas para ARM64. Os caminhos de DMA, energia, registradores e travas são simulados. Transferências reais, concorrência e temporização seguem pendentes. O candidato não foi instalado nesta revisão.

[Descritores](../validation/bam-dma-descriptor-20270101/descriptors.json) · [Layout](../validation/bam-dma-descriptor-20270101/descriptor-layout.json) · [Controle](../validation/bam-dma-descriptor-20270101/arm64.json) · [Funções brutas](../validation/bam-dma-descriptor-20270101/raw-functions.json) · [Runtime](../validation/bam-dma-descriptor-20270101/runtime.json) · [Versões](../validation/bam-dma-descriptor-20270101/versions.json) · [Metadados](../validation/bam-dma-descriptor-20270101/metadata.json) · [Reprodutibilidade](../validation/bam-dma-descriptor-20270101/reproducibility.json)

**Correspondência offline com a fonte OnePlus.** O código principal usa a fonte original da revisão fixada do OnePlus SM8850. A comparação com o módulo original do NX809J encontrou 33/33 funções com bytes brutos idênticos, runtime normalizado coincidente e 82/82 CRCs de importação iguais. Os CRCs vêm de 79 símbolos de objetos do kernel e três exportações do provedor `qcom_ipc_logging` compilado de fonte e comparado offline.

Duas compilações em diretórios novos produziram o mesmo SHA-256. A emulação ARM64 comparou 5.088 cenários com energia, registradores, logs e travas simulados, sem diferenças inesperadas. O teste cobre configuração, pausa, retomada, falhas de liberação e início e interrupções sem canais. Transferências físicas e concorrência seguem sem teste. A revisão ampliada acima cobre os caminhos simulados de liberação e início.

O candidato desta rodada não foi assinado nem instalado. O [ensaio histórico no aparelho](bam_dma-device-trial.md) utilizou outro candidato. A correspondência offline não comprova operação integral no aparelho.

A [variante opcional de energia](../references/nx809j-bam-dma/runtime-pm.patch) substitui cinco chamadas de `pm_runtime_get_sync` por `pm_runtime_resume_and_get`. Essa alteração equilibra a referência quando a retomada falha e muda o comportamento observado em 2.112 cenários simulados. Ela não é a variante de correspondência com o original.

## English

**Comparison with the running module.** The [read-only collection](../validation/bam-dma-descriptor-20270101/live-identity.json) confirmed the signed module hash and the previous trial Build ID in use. The [offline comparison](../validation/bam-dma-descriptor-20270101/previous-equivalence.json) against that module's payload matched 33/33 raw functions, 27/27 KCFI prefixes, versions and runtime sections. The fresh build has a different `vermagic` and Build ID and is unsigned. It was not installed. Runtime identity does not establish physical transfers.

**Pending queues.** [360 scenarios](../validation/bam-dma-descriptor-20270101/issue.json) checked queue movement and operation start. The cases include 72 empty queues, 96 busy FIFOs, 64 modeled power failures and 128 starts. Concurrent execution remains untested.

**Allocation and preparation.** ARM64 comparison passed 48 channel allocation and 960 scatter/gather preparation scenarios. These include 288 successful preparations and 144 transfers split into chunks. The test checks generated descriptors, callbacks and the allocated list, with 9 layout constants verified. All 27 identifiable KCFI prefixes match. [KCFI](../validation/bam-dma-descriptor-20270101/kcfi.json). Hardware DMA remains untested. [Results](../validation/bam-dma-descriptor-20270101/prep.json).

**Expanded descriptor review.** Two independent builds produced the same module (`ddeec625…`). ARM64 comparison passed 5,088 control and interrupt scenarios and another 4,992 start and release scenarios. The latter include 32 normal releases, 32 remote releases, 64 busy-channel attempts, 192 FIFO wraps and 608 partial-descriptor cases. The probe verified 59 ARM64 layout constants. DMA, power management, registers and locks are modeled. Real transfers, concurrency and timing remain untested. This candidate was not installed in this review.

[Descriptor evidence](../validation/bam-dma-descriptor-20270101/descriptors.json) · [Layout](../validation/bam-dma-descriptor-20270101/descriptor-layout.json) · [Control](../validation/bam-dma-descriptor-20270101/arm64.json) · [Raw functions](../validation/bam-dma-descriptor-20270101/raw-functions.json) · [Runtime](../validation/bam-dma-descriptor-20270101/runtime.json) · [Versions](../validation/bam-dma-descriptor-20270101/versions.json) · [Metadata](../validation/bam-dma-descriptor-20270101/metadata.json) · [Reproducibility](../validation/bam-dma-descriptor-20270101/reproducibility.json)

**Offline match with the OnePlus source.** The main code uses the pinned OnePlus SM8850 source. Comparison with the NX809J stock module found 33/33 identical raw function bodies, matching normalized runtime and 82/82 matching import CRCs. The CRCs cover 79 kernel object symbols and three exports from the source-built, offline-matched `qcom_ipc_logging` provider.

Two builds in fresh directories produced the same SHA-256. ARM64 emulation compared 5,088 scenarios with mocked power management, registers, logging and locks, with no unexpected differences. Coverage includes configuration, pause, resume, failed free and start, and interrupts without channels. Physical transfers and concurrency remain untested. The expanded review above covers modeled free and start paths.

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


Para reproduzir também os testes de descritores em duas compilações novas, use as mesmas variáveis e um novo diretório `OUT`. / To reproduce descriptor tests with two fresh builds, use the same environment variables and a new `OUT` directory.

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/bam_dma.ko OUT=/path/new-descriptor-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_bam_dma_descriptor_review.sh
~~~

Para incluir alocação e preparação na reprodução, execute o script abaixo. / To include allocation and preparation, run the script below.

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/bam_dma.ko OUT=/path/new-prep-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_bam_dma_prep_review.sh
~~~

A comparação com o ensaio anterior pode ser repetida com o arquivo assinado preservado e o novo módulo. / Repeat the previous-trial comparison using the preserved signed file and the new module.

~~~sh
python3 tools/audit_bam_dma_previous.py --previous-signed /path/previous-signed.ko --candidate /path/new/bam_dma.ko
python3 tools/collect_bam_dma_identity.py --adb /path/adb
~~~
