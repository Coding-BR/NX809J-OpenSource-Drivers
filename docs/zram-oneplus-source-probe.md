# ZRAM · reconstrução parcial offline / partial offline reconstruction

## Português

A candidata usa a revisão pública [OnePlus 94d8d14d](../references/nx809j-zram-source-probe/sources.json). O [patch](../references/nx809j-zram-source-probe/port.patch) adapta a inclusão do QPaCE e a abertura do dispositivo de apoio à API 6.12. Mantém a rejeição de um dispositivo de apoio sem páginas, conforme o kernel 6.12.

Na criação de dispositivos, a fonte OnePlus selecionava QPaCE quando disponível. A função compilada do NX809J chama a consulta de disponibilidade e não seleciona QPaCE nesse ponto. A candidata mantém a seleção desativada para reproduzir o comportamento observado. Essa adaptação é uma inferência a partir do binário e precisa de validação adicional.

Os 127 CRCs de importação coincidem. O kernel gerou 109 e os provedores recompilados geraram 18. O ZSMALLOC passou na comparação estrita. O QPaCE tem 10/10 CRCs de exportação e 10/10 prefixos KCFI coincidentes, com 20/22 funções brutas. Seu runtime permanece parcial.

No ZRAM, 53/58 corpos coincidem diretamente. A comparação que normaliza chamadas internas e verifica chamadas externas coincide em 57/58. A diferença restante é `backing_dev_store`. Em emulação ARM64 com serviços simulados, as seis sequências de criação coincidiram. Oito dos nove casos de configuração do dispositivo de apoio coincidiram. No tamanho zero, a candidata retorna EINVAL e preserva o dispositivo anterior, enquanto o original aceita a configuração no modelo simulado. O runtime completo continua divergente. A candidata não foi assinada, instalada ou testada fisicamente.

## English

The candidate uses the public [OnePlus 94d8d14d revision](../references/nx809j-zram-source-probe/sources.json). The [patch](../references/nx809j-zram-source-probe/port.patch) adapts the QPaCE include and backing-device opening to the 6.12 API. It retains the Linux 6.12 check for a backing device with no pages.

The OnePlus source selected QPaCE when available during device creation. The NX809J compiled function calls the availability check and does not select QPaCE at that point. The candidate disables selection to reproduce the observed behavior. This adaptation is inferred from the binary and needs further validation.

All 127 import CRCs match. The kernel generated 109 and rebuilt providers generated 18. ZSMALLOC passed strict comparison. QPaCE has 10/10 matching export CRCs and KCFI prefixes, and 20/22 raw functions. Its runtime remains partial.

For ZRAM, 53/58 bodies match directly. Normalizing internal calls and checking external calls gives 57/58. The remaining difference is `backing_dev_store`. Six creation sequences matched in ARM64 emulation with mocked services. Eight of nine backing-device cases matched. For zero size, the candidate returns EINVAL and preserves the previous device, while stock accepts the configuration in the simulated model. Full runtime still differs. The candidate was not signed, installed or physically tested.

## Evidências / Evidence

- [Fontes / Sources](../references/nx809j-zram-source-probe/sources.json) · [Provedores / Kernel providers](../references/nx809j-zram-source-probe/kernel-providers.json) · [Revisões / Reviewed sources](../references/nx809j-zram-source-probe/reviewed.json)
- [Resultado / Result](../validation/zram-oneplus-source-probe-candidate.json) · [Funções / Functions](../validation/zram-oneplus-source-probe/functions.json) · [Runtime](../validation/zram-oneplus-source-probe/runtime.json)
- [Criação / Creation](../validation/zram-oneplus-source-probe/add-emulation.json) · [Dispositivo de apoio / Backing device](../validation/zram-oneplus-source-probe/backing-emulation.json) · [Layout](../references/nx809j-zram-source-probe/layout.json)
- [QPaCE](../validation/zram-oneplus-source-probe/qpace_drv-report.json) · [ZSMALLOC](../validation/zram-oneplus-source-probe/zsmalloc-report.json)

## Reproduzir / Reproduce

Use Kbuild ARM64 preparado e Android Clang 12833971. O diretório de provedores deve conter os originais fixados nos manifestos. / Use prepared ARM64 Kbuild and Android Clang 12833971. The provider directory must contain the pinned originals. A saída deve ser nova. / The output directory must be new.

~~~sh
python3 tools/build_source_diagnostic.py --module zram \
  --reference nx809j-zram-source-probe --kernel-source /path/kernel-source \
  --kernel-out /path/prepared-kernel-out --stock /path/originals/zram.ko \
  --provider-directory /path/originals --test-python /path/venv/bin/python3 \
  --output /path/new-output
~~~

Para repetir a emulação, use Python com pyelftools e Unicorn. / For emulation, use Python with pyelftools and Unicorn.

~~~sh
python3 tools/test_zram_add_emulation.py --stock /path/originals/zram.ko \
  --candidate /path/new-output/module/zram.ko --output /path/add.json
python3 tools/test_zram_backing_emulation.py --stock /path/originals/zram.ko \
  --candidate /path/new-output/module/zram.ko --output /path/backing.json
~~~

O [probe de layout](../tools/zram_layout_probe.c) usa `zram_drv.h` e `zcomp.h` da revisão fixada. Para gerar o layout, copie os três arquivos para um diretório novo, crie um Makefile com `obj-m += probe.o` e compile `probe.o` pelo Kbuild com `CONFIG_ZRAM_WRITEBACK=1` e `CONFIG_QTI_PAGE_COMPRESSION_ENGINE=1` em KCFLAGS. / The layout probe uses the pinned headers. Build it with those defines, then extract the offsets.

~~~sh
python3 tools/read_zram_layout_probe.py --object /path/probe.o \
  --config /path/prepared-kernel-out/.config --output /path/layout.json
~~~

O layout depende da configuração do kernel. Os resultados simulados cobrem apenas os serviços e casos descritos. / Layout depends on the kernel configuration. Simulation covers only the listed services and cases.

## Limites do dispositivo de apoio · Backing-device boundaries

A [comparação ampliada](../validation/zram-backing-boundaries.json) executou 48 cenários ARM64 com serviços simulados e páginas de 4 KiB. Os tamanhos incluem limites abaixo, iguais e acima de uma página, dispositivos anteriores e falhas de abertura e alocação.

Em 42 cenários, retorno, estado e chamadas simuladas coincidiram. Nos seis cenários com menos de uma página, o modelo do original aceitou o dispositivo e a candidata retornou `-EINVAL`, fechou a nova referência e preservou o estado anterior. A proteção consta na fonte local do kernel 6.12 e evita dispositivos de tamanho zero, inclusive autorreferência. A diferença permanece registrada. O resultado não valida o restante do ZRAM nem o hardware.

The expanded comparison ran 48 ARM64 cases with mocked services and 4 KiB pages. Return values, state and calls matched in 42 cases. In six sub-page cases, the stock model accepted the device and the candidate returned `-EINVAL`, closed the new reference and preserved prior state. The local Linux 6.12 source contains this guard to prevent zero-sized devices, including self-reference. Full ZRAM and hardware equivalence remain unverified.

~~~sh
"$TEST_PYTHON" tools/test_zram_backing_boundaries.py \
  --stock /path/originals/zram.ko --candidate /path/build/module/zram.ko \
  --output /path/boundaries.json
~~~

## Revisão com Linux 6.12.23 / Linux 6.12.23 review

O [código estável do Linux](../references/nx809j-zram-linux-6.12.23/sources.json), fixado na revisão `83b4161a63b87ce40d9f24f09b5b006f63d95b7c`, rejeita dispositivos sem páginas antes de alocar o bitmap. O comentário do código cita a prevenção de autorreferência. Os arquivos foram preservados como referência de comparação, com hashes e licenças no manifesto.

A [nova execução](../validation/zram-upstream-guard-review.json) encontrou 42 coincidências e seis diferenças nos limites de 0 a 4095 bytes. O modelo retorna um ponteiro especial para a alocação de tamanho zero. A candidata retorna `-EINVAL` e preserva o dispositivo anterior. O original simulado aceita a configuração. A proteção foi mantida e a divergência continua aberta. Não houve teste no aparelho.

The [Linux stable source](../references/nx809j-zram-linux-6.12.23/sources.json) rejects devices with no pages before bitmap allocation. Its comment cites prevention of self-reference. The files are comparison references with hashes and licenses in the manifest.

The [new run](../validation/zram-upstream-guard-review.json) found 42 matches and six differences at 0 to 4095 bytes. The model returns a special pointer for a zero-byte allocation. The candidate returns `-EINVAL` and preserves the previous device. Simulated stock accepts the configuration. The guard remains in place and the difference remains open. No device test occurred.

## Variante experimental com comportamento do original / Stock-behavior experiment

A [variante experimental](../references/nx809j-zram-source-probe/stock-boundary-experiment.patch) remove a rejeição antecipada de dispositivos sem páginas para reproduzir o binário do NX809J. A variante anterior permanece preservada. O Linux 6.12.23 mantém essa proteção para evitar autorreferência. A diferença exige atenção antes de qualquer ensaio físico.

[Dois builds independentes](../validation/zram-stock-boundary/summary.json) produziram o mesmo SHA-256. Coincidiram 58/58 funções brutas, 127/127 CRCs de importação, 46/46 marcadores KCFI e 1.050/1.050 relocações simbólicas. A comparação normalizada de runtime passou. As diferenças em seções alocadas ficaram nas etiquetas de alocação, metadados, Build ID e duas linhas de `__bug_table`. Os flags dessas entradas coincidem. O original contém `built_with=DDK`, ausente na compilação local.

Passaram 48/48 casos de limites e 6/6 sequências de criação em emulação. A [sondagem dos provedores](../validation/zram-stock-boundary/provider-versions.json) conferiu 8 CRCs do QPaCE e 10 do ZSMALLOC nos arquivos e identidades ativos. A tabela de 127 versões usa 109 do kernel e 18 dos provedores compilados, preservados em [tabela](../references/nx809j-zram-source-probe/source-providers.symvers). A [fonte QPaCE](qpace-drv-review.md) continua parcial e o caminho físico de DMA não foi comprovado.

**Sem instalação.** O ZRAM original está em uso como swap no aparelho. A troca afeta memória e boot e exige autorização específica, backup e recuperação verificados. A igualdade de funções e as simulações ainda não comprovam operação física completa.

The [experimental variant](../references/nx809j-zram-source-probe/stock-boundary-experiment.patch) removes the early zero-page rejection to reproduce the NX809J binary. The prior variant is preserved. Linux 6.12.23 retains the guard to prevent self-reference. This difference warrants review before any physical trial.

[Two independent builds](../validation/zram-stock-boundary/summary.json) produced the same SHA-256. All 58 raw functions, 127 import CRCs, 46 KCFI tags and 1,050 symbolic relocations matched. Normalized runtime passed. Allocated-section differences were limited to allocation tags, metadata, Build ID and two `__bug_table` line numbers. The entry flags match. Stock contains `built_with=DDK`, absent from the local build.

All 48 boundary cases and six creation sequences passed in emulation. The [provider check](../validation/zram-stock-boundary/provider-versions.json) verified eight QPaCE and ten ZSMALLOC CRCs against active files and identities. The [version table](../references/nx809j-zram-source-probe/source-providers.symvers) contains 109 kernel and 18 source-built provider versions. [QPaCE source](qpace-drv-review.md) remains partial and physical DMA remains unverified.

**No installation.** Stock ZRAM is in use as swap on the phone. Replacing it affects memory and boot and requires specific authorization and verified recovery. Matching functions and simulations do not prove complete physical operation.

### Reproduzir / Reproduce

~~~sh
TEST_PYTHON=/path/venv/bin/python3 bash tools/build_zram_stock_boundary_review.sh \
  /path/kernel-source /path/prepared-kernel-out \
  references/nx809j-zram-source-probe/source-providers.symvers \
  /path/stock/zram.ko /path/new-output
~~~

Use Clang Android r536225 no `PATH`. A saída deve ser nova. O script não acessa o aparelho. / Use Android Clang r536225 in `PATH`. The output must be new. The build script does not access the phone.
