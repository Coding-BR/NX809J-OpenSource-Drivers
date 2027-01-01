# FastRPC · revisão offline / offline review

## Configuração do aparelho · 2027-01-01 / Device configuration

O [FastRPC na configuração revisada](../validation/fastrpc-device-config-20270101/) foi compilado duas vezes com arquivos completos idênticos. Os 184 CRCs de importação e três exportações coincidem. Foram gerados 180 CRCs do kernel e quatro de provedores diretos. Dependências transitivas dos provedores ainda usam dados diagnósticos do original.

Dos 225 corpos, 207 coincidem em bytes brutos. A auditoria normalizada reconhece 224. `fastrpc_dspsignal_wait` permanece diferente em tamanho. As 171 marcas KCFI compartilhadas coincidem. O runtime completo ainda diverge. Treze testes ARM64 passaram com serviços simulados, incluindo abertura, conexão, sessões, envio e espera. Os relatórios individuais registram a cobertura. Nenhum teste executou o DSP físico.

Uma [consulta somente de leitura](../validation/fastrpc-device-config-20270101/live.json) confirmou o ID original em execução e o hash original no arquivo montado. A candidata permanece parcial, sem assinatura e sem instalação. O `vermagic` difere conforme a [análise de versão](module-vermagic-provenance.md). A aprovação dos testes simulados não comprova equivalência integral ou funcionamento no telefone.

Two device-config builds produced identical full files. All 184 import CRCs and three exports match. The source-generated inputs include 180 kernel CRCs and four direct provider CRCs. Provider transitive imports still use stock diagnostic data.

Of 225 function bodies, 207 match raw and 224 match after the reviewed normalization. `fastrpc_dspsignal_wait` still differs in size. All 171 shared KCFI tags match. Full runtime differs. Thirteen ARM64 tests passed with modeled services, including creation, attach, sessions, send and wait. Hardware and DSP execution remain untested. The candidate is partial, unsigned and uninstalled. A read-only device check matched the live stock build ID and mounted stock file hash.

### Reprodução na configuração do aparelho / Device-config reproduction

Prepare uma saída isolada do kernel conforme a [revisão de configuração](kernel-config-device-review.md). Use uma pasta nova em `NEW_DIR` sem espaços ou parênteses. Os comandos escrevem somente arquivos locais.

~~~sh
python3 tools/prepare_fastrpc_device_plans.py \
  --config "$ISOLATED_KERNEL_OUT/.config" --output "$NEW_DIR/plans"

for entry in "kernel frpc-adsprpc kernel-crc-plan" \
             "mem-buf mem_buf_dev mem-buf-kernel-crc-plan" \
             "gh-rm gh_rm_drv gh-rm-kernel-crc-plan" \
             "mem-prot mem-prot mem-prot-kernel-crc-plan"; do
  set -- $entry
  python3 tools/build_kernel_import_crcs.py --serial-targets \
    --kernel "$KERNEL_SOURCE" --build "$ISOLATED_KERNEL_OUT" \
    --stock "$STOCK_DIR/$2.ko" --plan "$NEW_DIR/plans/$3.json" \
    --output "$NEW_DIR/$1-crcs.json"
done

python3 tools/build_fastrpc_gunyah_chain.py --device-config \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock-dir "$STOCK_DIR" --stock-symvers "$STOCK_SYMVERS" \
  --kernel-crcs "$NEW_DIR/gh-rm-crcs.symvers" \
  --mem-prot-kernel-crcs "$NEW_DIR/mem-prot-crcs.symvers" --output "$NEW_DIR/gunyah"
python3 tools/build_fastrpc_source_providers.py --device-config \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock-dir "$STOCK_DIR" --stock-symvers "$STOCK_SYMVERS" \
  --kernel-crcs "$NEW_DIR/kernel-crcs.symvers" --xarray-crcs "$NEW_DIR/mem-buf-crcs.symvers" \
  --chain-symvers "$NEW_DIR/gunyah/chain.symvers" --chain-report "$NEW_DIR/gunyah/report.json" \
  --output "$NEW_DIR/providers"
python3 tools/build_fastrpc_source_review.py --device-config \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/frpc-adsprpc.ko" --stock-symvers "$STOCK_SYMVERS" \
  --source-symvers "$NEW_DIR/providers/source-providers-owned.symvers" --output "$NEW_DIR/candidate"
python3 tools/build_fastrpc_layout.py --device-config --kernel "$KERNEL_SOURCE" \
  --kernel-out "$ISOLATED_KERNEL_OUT" --output "$NEW_DIR/layout"
python3 tools/run_fastrpc_arm64_suite.py --stock "$STOCK_DIR/frpc-adsprpc.ko" \
  --candidate "$NEW_DIR/candidate/build-a/frpc-adsprpc.ko" \
  --layout "$NEW_DIR/layout/fastrpc_layout.o" --output "$NEW_DIR/arm64"
~~~

## Revisão de 2027-01-01 / 2027-01-01 review

A criação do dispositivo agora preserva o estado anterior quando a alocação falha, conforme observado no original. Os 60 cenários ARM64 de criação coincidiram com o original com o attach simulado. A espera de sinais passou em 22.400 cenários, incluindo estados de limite. O DSP e a execução física seguem sem teste.

Device creation now preserves the previous state on allocation failure, as observed in stock. All 60 ARM64 creation scenarios matched with attach modeled. Signal wait passed 22,400 scenarios including boundary states. DSP and physical execution remain untested.

Duas compilações independentes produziram `53918225b4aff0e65eebbec3ca573967f87b9c4f7381e28d8339a5cb2597af35`. Os 184 CRCs de importação e três exportações coincidem. Dos 225 corpos, 207 coincidem em bytes e 224 após normalizar desvios diretos. `fastrpc_dspsignal_wait` ainda difere em tamanho. A auditoria de referências reconheceu 224 corpos com regiões de dados revisadas. O runtime não coincide. Sem instalação.

Two independent builds produced the same hash. All 184 import CRCs and three exports match. Of 225 function bodies, 207 match raw and 224 after direct-branch normalization. `fastrpc_dspsignal_wait` still differs in size. The reference audit matched 224 bodies using reviewed data regions. Runtime differs. No installation.

[Evidências / Evidence](../validation/fastrpc-adsprpc-create-20270101/build-report.json) · [Criação / Creation](../validation/fastrpc-adsprpc-create-20270101/create-arm64.json) · [Espera / Wait](../validation/fastrpc-adsprpc-create-20270101/signal-arm64.json) · [Funções / Functions](../validation/fastrpc-adsprpc-create-20270101/functions.json) · [Runtime](../validation/fastrpc-adsprpc-create-20270101/runtime.json).

A conexão FastRPC foi comparada em 1.600 cenários ARM64. A busca do domínio de sensores executou no código nativo, incluindo nomes divergentes, todas as posições e domínio indisponível. A alocação de sessão, a chamada ao DSP e o debugfs foram simulados. Nenhum hardware foi testado.

FastRPC attach matched in 1,600 ARM64 scenarios. Sensor-domain lookup ran in native code, including mismatched names, every slot and unavailable domains. Session allocation, DSP invocation and debugfs were modeled. Hardware was not tested. [Attach](../validation/fastrpc-adsprpc-create-20270101/attach-arm64.json).

O envio de informações de CPU na conexão raiz coincidiu em 64 cenários ARM64. Foram cobertos cache, falha de envio, falha de conexão e falta de memória. A conexão e o DSP foram simulados. [Teste](../validation/fastrpc-adsprpc-create-20270101/cpuinfo-arm64.json).

Root-attach CPU information dispatch matched in 64 ARM64 scenarios covering cache, send failure, attach failure and allocation failure. Attach and DSP were modeled.

A seleção de sessões coincidiu em 28.976 cenários ARM64 com o original. Os testes cobriram reutilização, pools compartilhados, sessões seguras, VM confiável, contagem de uso e limites de 50 entradas. Bloqueios foram simulados e nenhum SMMU físico foi exercitado. [Teste](../validation/fastrpc-adsprpc-create-20270101/session-arm64.json).

Session selection matched stock in 28,976 ARM64 scenarios covering reuse, shared pools, secure sessions, trusted VMs, use counts and the 50-entry boundary. Locks were modeled and no physical SMMU was exercised.

Os 171 prefixos KCFI identificados e os seis IDs absolutos de tipo coincidem com o original. A comparação cobre os símbolos emitidos, sem comprovar chamadas indiretas em execução. [Relatório](../validation/fastrpc-adsprpc-create-20270101/kcfi-typeids.json).

All 171 identified KCFI prefixes and six absolute type IDs match stock. The comparison covers emitted symbols and does not establish runtime indirect calls.

A conexão integrada com seleção de sessão e busca de sensores coincidiu em 20.736 cenários ARM64. As rotinas do módulo executaram juntas, com chamadas ao DSP, bloqueios e debugfs simulados. Concorrência e hardware seguem sem validação. [Teste integrado](../validation/fastrpc-adsprpc-create-20270101/attach-session-arm64.json).

Integrated attach, session selection and sensor lookup matched in 20,736 ARM64 scenarios. DSP calls, locks and debugfs were modeled. Concurrency and hardware remain unverified.

Com as duas etiquetas de rastreamento habilitadas na emulação, a espera passou em 16.200 cenários. Foram modelados CPU, callbacks e estado de preempção. A comparação de regiões somente leitura cobre os 72 bytes e suas duas relocações. Testes de alteração de byte e de destino de relocação detectaram ambas as mudanças. A descompilação Ghidra mostrou as mesmas transições gerais de estado, com limites de análise. [Rastreamento](../validation/fastrpc-adsprpc-create-20270101/trace-wait-arm64.json) · [Auditoria](../validation/fastrpc-adsprpc-create-20270101/functions-reviewed-regions.json) · [Ghidra](../validation/fastrpc-adsprpc-create-20270101/ghidra-wait-summary.json).

With both trace jump labels enabled in emulation, wait passed 16,200 scenarios. CPU, callbacks and preemption state were modeled. The read-only region comparison covers 72 bytes and two relocations. Byte and relocation mutation tests both detected changes. Ghidra decompilation showed the same broad state transitions within its limitations.

A inicialização e o encerramento coincidiram em 216 cenários ARM64, incluindo falhas de registro e colisões na tabela de domínios. No modelo, quatro entradas no mesmo bucket resultaram em uma remoção e três entradas restantes em ambos os módulos. O efeito com o alocador real e a concorrência segue sem teste. [Relatório](../validation/fastrpc-adsprpc-create-20270101/init-exit-arm64.json).

Initialization and shutdown matched in 216 ARM64 scenarios, including registration failures and domain-table collisions. In the model, four entries in one bucket produced one removal and three remaining entries in both modules. Real allocator behavior and concurrency remain untested.

## Pontos de rastreamento e transições / Trace sites and transitions

A espera passou em [11.250 cenários adicionais](../validation/fastrpc-adsprpc-create-20270101/wait-interleavings.json) com mudanças de estado modeladas após liberar e antes de readquirir o bloqueio. A ordem de bloqueios, os retornos e o estado final coincidiram. O teste não executa bloqueios reais nem o DSP.

A [comparação das 81 entradas de salto](../validation/fastrpc-adsprpc-create-20270101/jump-labels.json) identificou os dois pontos da espera pelos rótulos `wait` e `wakeup`. As posições mudaram com o tamanho da função. As instruções, destinos identificados, chaves e demais entradas foram conferidos dentro do escopo do comparador. [Três mutações](../validation/fastrpc-adsprpc-create-20270101/jump-label-mutations.json) foram detectadas. A função ainda difere em bytes e o runtime completo permanece sem equivalência comprovada.

Wait passed 11,250 additional scenarios with state changes modeled after unlock and before relock. Lock order, returns and final state matched. Real locks and DSP execution remain untested. The jump-table comparison identified both wait sites by their trace labels. All 81 entries matched under the documented normalization. Three mutations were detected. The function still differs in bytes and full runtime equivalence remains unproven.

## Revisão de fontes da espera / Wait source review

Foram consultadas cinco revisões públicas de OnePlus, LineageOS, Xiaomi e Sony para SM8850. Os arquivos e revisões estão fixados por hash no [registro de fontes](../references/nx809j-fastrpc-source-review/wait-source-review-20270101.json). As variantes diferem no tratamento de estados imediatos, na ordem de reinicialização da conclusão ou no uso do tempo de espera. Nenhuma foi incorporada.

Duas execuções independentes da experiência compilaram a fonte atual e três variantes com `switch`. Todas mantiveram 224 correspondências normalizadas e a espera com 796 bytes, diante de 808 no original. A candidata principal permanece inalterada. [Experiência reproduzível](../tools/experiment_fastrpc_wait_source.py).

Five public revisions were reviewed. Their pinned URLs and hashes are in the source record. None was incorporated. Two independent runs built the current source and three switch variants. All retained 224 normalized matches and a 796-byte wait function, compared with 808 bytes in stock. The main candidate remains unchanged.

## Português

O [código candidato](../variants/nx809j-fastrpc-port/) combina revisões públicas OnePlus e OPPO para SM8850. O [manifesto](../variants/nx809j-fastrpc-port/sources.json) fixa URLs, hashes e adaptações. O [patch](../references/nx809j-fastrpc-source-review/fastrpc.patch) registra as alterações em texto com finais de linha normalizados. As demais fontes preservam os bytes originais.

Duas compilações ARM64 produziram o mesmo SHA-256. Os 184 CRCs de importação e as três exportações coincidem com o módulo original. Os 184 CRCs diretos são gerados de fontes, com 180 do kernel e quatro de dois provedores. O `mem_buf_dev` recompila com 104/104 versões coincidentes. Sete vêm de fontes. As outras 97 usam a tabela original de diagnóstico. O `gh_rm_drv` e o gerenciador de heap também coincidem em 85/85 e 19/19 versões. Seus 13 e cinco imports de origem foram gerados a partir de fontes. A etapa inicial do `qcom-scm` tinha 11 versões ausentes. A revisão complementar recuperou as 11. O SCM agora coincide em 93/93 importações, 98/98 exportações e 132/132 funções em bytes. Treze importações vêm de fontes e 80 da tabela de diagnóstico. O firmware segue sem teste. O `qcom_glink` mantém a correção de limites. Sem teste no aparelho.

Dos 225 corpos de função, 207 coincidem em bytes brutos e 224 após normalizar destinos de desvios diretos. `fastrpc_dspsignal_wait` ainda difere em bytes. A auditoria de relocações reconhece 224 corpos após revisar a string constante e a estrutura de 72 bytes usadas pelas rotinas. O runtime apresenta diferenças em código e nas relocações de alternativas e saltos. Dados e tabelas selecionados coincidem conforme o relatório. A equivalência integral permanece pendente.

A revisão recuperou as notificações de processos dinâmicos, a consulta de PIDs e o tratamento de sinal já recebido. O Kbuild habilita mem_buf e GLINK para o diagnóstico e prioriza o cabeçalho GLINK do fabricante. As diferenças restantes de código e runtime precisam de revisão adicional. Nenhum módulo foi assinado, instalado ou testado no aparelho nesta rodada. Não carregar a candidata.

A espera de sinais coincidiu em 22.400 cenários ARM64 simulados, incluindo cancelamento, ausência de grupo, valores de tempo limite e estados após despertar. Os offsets da candidata foram conferidos em um objeto ARM64 compilado. Bloqueios, espera e conversão de tempo foram simulados. Concorrência real, tracepoints ativos e DSP seguem sem teste. O [relatório](../validation/fastrpc-adsprpc-create-20270101/signal-arm64.json) registra o escopo.

O `ioctl` também coincidiu em 480 cenários de erros e encerramento, 54 consultas de informações em cache e 40 falhas iniciais de comandos. As cópias de usuário e os serviços do kernel foram simulados. Consultas sem cache e criação do dispositivo foram testadas separadamente em simulação. Outras operações bem-sucedidas seguem pendentes. O [relatório](../validation/fastrpc-adsprpc-create-20270101/ioctl-arm64.json) registra o escopo.

## English

The [candidate](../variants/nx809j-fastrpc-port/) combines pinned public OnePlus and OPPO SM8850 revisions. The [manifest](../variants/nx809j-fastrpc-port/sources.json) records URLs, hashes and adaptations. The [patch](../references/nx809j-fastrpc-source-review/fastrpc.patch) uses normalized line endings. Unmodified files retain their upstream bytes.

Two ARM64 builds produced identical SHA-256 hashes. All 184 import CRCs and three exports match stock. The 184 direct CRCs are source-generated, with 180 from kernel objects and four from providers. `mem_buf_dev` matches 104/104 import versions. Seven are source-generated and 97 use the stock diagnostic table. `gh_rm_drv` and the heap manager also match 85/85 and 19/19 versions. Their 13 and five source imports were generated from source. The initial `qcom-scm` stage had 11 missing versions. The supplemental review recovered all 11. SCM now matches 93/93 imports, 98/98 exports and 132/132 raw functions. Thirteen imports are source-generated and 80 use the diagnostic table. Firmware remains untested. `qcom_glink` retains its bounds correction. No device test.

Of 225 function bodies, 207 match raw bytes and 224 match after direct-branch normalization. `fastrpc_dspsignal_wait` still differs in bytes. The relocation audit matches 224 bodies after reviewing the constant string and 72-byte structure used by the routines. Runtime code, alternative relocations and jump relocations differ. Selected data and tables match as recorded in the report. Full equivalence remains unverified.

The review restored dynamic-process notifications, PID queries and handling of an already-signaled completion. Kbuild enables mem_buf and GLINK for diagnosis and prioritizes the vendor GLINK header. The remaining code and runtime differences require review. No signing, installation or device testing occurred in this round. Do not load the candidate.

Signal-wait behavior matched in 22,400 emulated ARM64 scenarios covering cancellation, missing groups, timeouts and post-wakeup states. Candidate offsets were checked against a compiled ARM64 layout object. Locks, waits and time conversion were mocked. Real concurrency, active tracepoints and DSP hardware remain untested. The [report](../validation/fastrpc-adsprpc-create-20270101/signal-arm64.json) records the scope.

The `ioctl` matched in 480 error and teardown scenarios, 54 cached information queries and 40 early command failures. User copies and kernel services were modeled. Uncached queries and device creation are covered separately in simulation. Other successful operations remain untested. The [report](../validation/fastrpc-adsprpc-create-20270101/ioctl-arm64.json) records the scope.

## Evidências e reprodução / Evidence and reproduction

[Build](../validation/fastrpc-adsprpc-source-20261231/build-report.json) · [Desvios / Branches](../validation/fastrpc-adsprpc-source-20261231/branches.json) · [Funções / Functions](../validation/fastrpc-adsprpc-source-20261231/functions.json) · [Runtime](../validation/fastrpc-adsprpc-source-20261231/runtime.json)

Use Clang ARM64 no PATH, Python com pyelftools, modprobe e um diretório isolado de saída do kernel com a configuração fixada no manifesto. Use an isolated prepared kernel output directory and a new output path without spaces or parentheses. Os comandos gravam somente arquivos locais de compilação. The commands write local build files only.

~~~sh
python3 tools/build_kernel_import_crcs.py \
  --kernel "$KERNEL_SOURCE" --build "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/frpc-adsprpc.ko" \
  --plan references/nx809j-fastrpc-source-review/kernel-crc-plan.json \
  --output "$NEW_DIR/kernel-crcs.json"

python3 tools/build_kernel_import_crcs.py \
  --kernel "$KERNEL_SOURCE" --build "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/mem_buf_dev.ko" \
  --plan references/nx809j-fastrpc-source-review/mem-buf-kernel-crc-plan.json \
  --output "$NEW_DIR/xarray-crcs.json"

python3 tools/build_kernel_import_crcs.py \
  --kernel "$KERNEL_SOURCE" --build "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/gh_rm_drv.ko" \
  --plan references/nx809j-fastrpc-source-review/gh-rm-kernel-crc-plan.json \
  --output "$NEW_DIR/gh-rm-crcs.json"

python3 tools/build_kernel_import_crcs.py \
  --kernel "$KERNEL_SOURCE" --build "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/mem-prot.ko" \
  --plan references/nx809j-fastrpc-source-review/mem-prot-kernel-crc-plan.json \
  --output "$NEW_DIR/mem-prot-crcs.json"

python3 tools/build_fastrpc_gunyah_chain.py \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock-dir "$STOCK_DIR" --stock-symvers "$STOCK_DIAGNOSTIC_SYMVERS" \
  --kernel-crcs "$NEW_DIR/gh-rm-crcs.symvers" \
  --mem-prot-kernel-crcs "$NEW_DIR/mem-prot-crcs.symvers" \
  --output "$NEW_DIR/gunyah-chain"

python3 tools/build_fastrpc_source_providers.py \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock-dir "$STOCK_DIR" --stock-symvers "$STOCK_DIAGNOSTIC_SYMVERS" \
  --kernel-crcs "$NEW_DIR/kernel-crcs.symvers" --xarray-crcs "$NEW_DIR/xarray-crcs.symvers" \
  --chain-symvers "$NEW_DIR/gunyah-chain/chain.symvers" \
  --chain-report "$NEW_DIR/gunyah-chain/report.json" \
  --output "$NEW_DIR/providers"

python3 tools/build_kernel_import_crcs.py \
  --kernel "$KERNEL_SOURCE" --build "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/qcom-scm.ko" \
  --plan references/nx809j-fastrpc-source-review/scm-kernel-crc-plan.json \
  --output "$NEW_DIR/scm-crcs.json"

python3 tools/build_fastrpc_scm_chain.py \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock-dir "$STOCK_DIR" --stock-symvers "$STOCK_DIAGNOSTIC_SYMVERS" \
  --scm-kernel-crcs "$NEW_DIR/scm-crcs.symvers" \
  --mem-prot-kernel-crcs "$NEW_DIR/mem-prot-crcs.symvers" \
  --gh-rm-provider "$NEW_DIR/providers/gh_rm_drv" \
  --gh-rm-report "$NEW_DIR/providers/source-abi.json" \
  --output "$NEW_DIR/scm-chain"

python3 tools/build_fastrpc_source_review.py \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/frpc-adsprpc.ko" --stock-symvers "$STOCK_DIAGNOSTIC_SYMVERS" \
  --source-symvers "$NEW_DIR/providers/source-providers-owned.symvers" \
  --output "$NEW_DIR/fastrpc"
~~~

Para repetir a simulação, instale as dependências listadas em [requirements](../tools/requirements-fastrpc-emulation.txt) no ambiente Python de trabalho. To repeat the simulation, use the listed Python dependencies.

~~~sh
python3 tools/build_fastrpc_layout.py \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --output "$NEW_DIR/layout"

python3 tools/test_fastrpc_signal_arm64.py \
  --stock "$STOCK_DIR/frpc-adsprpc.ko" \
  --candidate "$NEW_DIR/fastrpc/build-a/frpc-adsprpc.ko" \
  --layout "$NEW_DIR/layout/fastrpc_layout.o"

python3 tools/test_fastrpc_ioctl_arm64.py \
  --stock "$STOCK_DIR/frpc-adsprpc.ko" \
  --candidate "$NEW_DIR/fastrpc/build-a/frpc-adsprpc.ko" \
  --layout "$NEW_DIR/layout/fastrpc_layout.o"
~~~

O diretório de saída do kernel deve ser isolado e gravável. A tabela de diagnóstico continua sendo usada nas dependências transitivas não reconstruídas dos provedores. O [relatório de origem dos CRCs](../validation/fastrpc-adsprpc-source-20261231/source-abi.json) registra os símbolos não resolvidos. / Use a writable isolated kernel output directory. Stock diagnostic CRCs remain in use for unrebuilt transitive imports.

Fontes utilizadas / Sources used

- [OnePlus FastRPC, revisão inicial / initial revision](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/7122d08fa2f3dc5e6f3da61fde10b596d7b61aea/vendor/qcom/opensource/dsp-kernel)
- [OnePlus FastRPC, cabeçalhos e transporte / headers and transport](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/dsp-kernel)
- [OPPO FastRPC, sysfs e ciclo de vida / sysfs and lifecycle](https://github.com/oppo-source/android_kernel_modules_and_devicetree_oppo_sm8850/tree/9c00d76025550b3e60b25ea1e210cf3160540f6c/vendor/qcom/opensource/dsp-kernel)
- [Linux 6.12, módulos externos / external modules](https://docs.kernel.org/6.12/kbuild/modules.html)

[Relatório da cadeia Gunyah / Gunyah chain report](../validation/fastrpc-adsprpc-source-20261231/gunyah-chain.json) · [CRCs gerados / Generated CRCs](../validation/fastrpc-adsprpc-source-20261231/gunyah-chain.symvers)

[SCM complementar / Supplemental SCM](../validation/fastrpc-adsprpc-source-20261231/scm-chain.json) · [Funções / Functions](../validation/fastrpc-adsprpc-source-20261231/scm-functions.json) · [Runtime](../validation/fastrpc-adsprpc-source-20261231/scm-runtime.json)

## Consulta de capacidade / Capability query

~~~sh
python3 tools/test_fastrpc_capability_arm64.py \
  --stock "$STOCK_DIR/frpc-adsprpc.ko" \
  --candidate "$NEW_DIR/fastrpc/build-a/frpc-adsprpc.ko" \
  --layout "$NEW_DIR/layout/fastrpc_layout.o"
~~~

O gerador de provedores também grava a tabela com os proprietários corrigidos e o relatório de propriedade. / The provider builder also writes the corrected ownership table and its report.

## Rastreamento e regiões revisadas / Tracing and reviewed regions

Os caminhos de rastreamento são ativados apenas na memória do emulador. O teste valida também a restauração do estado de preempção modelado. A auditoria de regiões compara bytes e destinos das relocações, usando os limites revisados em [regiões](../references/nx809j-fastrpc-source-review/ioctl-rodata-regions.json). Alterações artificiais nos bytes e na relocação são verificadas em cópias temporárias.

Trace paths are enabled only in emulator memory. The test also checks restoration of modeled preemption state. Region auditing compares bytes and relocation targets using reviewed boundaries. Artificial byte and relocation changes are checked on temporary copies.

~~~sh
python3 tools/test_fastrpc_trace_wait_arm64.py \
  --stock "$STOCK" --candidate "$CANDIDATE" --layout "$LAYOUT"
python3 tools/audit_arm64_function_differences.py \
  --stock "$STOCK" --candidate "$CANDIDATE" --merge-constants \
  --rodata-cstrings --rodata-regions references/nx809j-fastrpc-source-review/ioctl-rodata-regions.json
python3 tools/test_fastrpc_rodata_regions.py --candidate "$CANDIDATE" \
  --regions references/nx809j-fastrpc-source-review/ioctl-rodata-regions.json
~~~

`STOCK` e `CANDIDATE` identificam os módulos ARM64. `LAYOUT` é o objeto gerado por `tools/build_fastrpc_layout.py`. / `STOCK` and `CANDIDATE` identify the ARM64 modules. `LAYOUT` is the object generated by `tools/build_fastrpc_layout.py`.

## Montagem de mensagens / Message construction

A rotina ARM64 de envio produziu a mesma mensagem do original em 1.200 cenários, incluindo 360 rejeições de prioridade. A comparação cobre PID, TID, domínio do contexto, identificador, escalares, endereço e tamanho alinhado. O teste para na entrada do transporte. O envio, os pontos de rastreamento e o DSP não foram executados. Os offsets vieram de um objeto compilado com os cabeçalhos da candidata e foram conferidos pela execução contra ambos os módulos. Sem instalação.

The ARM64 send routine matched stock in 1,200 cases, including 360 priority rejections. The comparison covers PID, TID, context domain, handle, scalars, address and aligned size. The test stops at transport entry. Transport, tracing and DSP execution remain untested. Offsets come from an object compiled with candidate headers and were checked through execution against both modules. No installation.

[Resultado / Result](../validation/fastrpc-adsprpc-create-20270101/send-arm64.json)

~~~sh
python3 tools/test_fastrpc_send_arm64.py \
  --stock "$STOCK" --candidate "$CANDIDATE" --layout "$NEW_DIR/layout/fastrpc_layout.o"
~~~

O envio completo e o histórico de transmissão coincidiram em 648 cenários ARM64. Foram comparados retorno, registro da mensagem, erro, timestamp e avanço ou reinício do índice. O transporte, relógio e bloqueios foram simulados. Os pontos de rastreamento permaneceram desativados. Não houve comunicação com o DSP nem instalação.

Full send completion and transmit history matched in 648 ARM64 scenarios. Return values, message records, errors, timestamps and index wrap were compared. Transport, clock and locks were modeled. Tracepoints remained disabled. No DSP communication or installation occurred.

[Histórico TX / TX history](../validation/fastrpc-adsprpc-create-20270101/tx-log-arm64.json)

~~~sh
python3 tools/test_fastrpc_tx_log_arm64.py \
  --stock "$STOCK" --candidate "$CANDIDATE" --layout "$NEW_DIR/layout/fastrpc_layout.o"
~~~
