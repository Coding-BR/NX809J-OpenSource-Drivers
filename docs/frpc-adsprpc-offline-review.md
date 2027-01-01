# FastRPC · revisão offline / offline review

## Revisão de 2027-01-01 / 2027-01-01 review

O vínculo de dependências foi corrigido. A tabela anterior atribuía cinco símbolos a `vmlinux`, embora os provedores do aparelho sejam `qcom-scm` e `pdr_interface`. A correção preserva os CRCs de fontes e confere os CRCs exportados pelos módulos originais. A nova candidata reproduz `depends`, `vermagic` e aliases do original. Duas compilações ARM64 independentes produziram o SHA-256 `09e81905de52f8d3dc69be5b9739c575f40c9cc82a3f15b7c25cb815c1b921b3`. Os 184 CRCs de importação e as três exportações coincidem. [Relatório](../validation/fastrpc-adsprpc-capability-20270101/build-report.json) · [Propriedade dos símbolos](../validation/fastrpc-adsprpc-capability-20270101/provider-ownership.json).

As consultas de capacidade sem cache coincidiram em 1.296 cenários simulados, incluindo 216 chamadas ao DSP modelado, falhas de cópia e alocação, limites de atributos e busca de domínio dinâmico. Os 8.750 cenários de espera e os testes anteriores de ioctl passaram novamente na nova candidata. [Capacidade](../validation/fastrpc-adsprpc-capability-20270101/capability-arm64.json) · [Espera](../validation/fastrpc-adsprpc-capability-20270101/signal-arm64.json) · [Ioctl](../validation/fastrpc-adsprpc-capability-20270101/ioctl-arm64.json).

Ainda há duas funções divergentes após normalização e diferenças no runtime. A equivalência integral continua pendente. A sondagem somente de leitura confirmou as identidades originais de FastRPC e `zte_tpd` em execução. Nenhuma candidata foi instalada. [Identidades no aparelho](../validation/nx809j-tpd-fastrpc-live-identity.json).

Provider ownership was corrected for five symbols previously assigned to `vmlinux`. The source CRCs are unchanged and checked against the stock provider exports. The rebuilt module matches stock dependency metadata, vermagic and aliases. Two independent ARM64 builds matched, as did 184 import CRCs and three exports. The 1,296 simulated capability scenarios, 8,750 signal-wait scenarios and earlier ioctl checks passed. Two normalized functions and runtime sections remain unresolved. Read-only device inspection confirmed stock FastRPC and `zte_tpd` identities. No candidate was installed.

## Português

O [código candidato](../variants/nx809j-fastrpc-port/) combina revisões públicas OnePlus e OPPO para SM8850. O [manifesto](../variants/nx809j-fastrpc-port/sources.json) fixa URLs, hashes e adaptações. O [patch](../references/nx809j-fastrpc-source-review/fastrpc.patch) registra as alterações em texto com finais de linha normalizados. As demais fontes preservam os bytes originais.

Duas compilações ARM64 produziram o mesmo SHA-256. Os 184 CRCs de importação e as três exportações coincidem com o módulo original. Os 184 CRCs diretos são gerados de fontes, com 180 do kernel e quatro de dois provedores. O `mem_buf_dev` recompila com 104/104 versões coincidentes. Sete vêm de fontes. As outras 97 usam a tabela original de diagnóstico. O `gh_rm_drv` e o gerenciador de heap também coincidem em 85/85 e 19/19 versões. Seus 13 e cinco imports de origem foram gerados a partir de fontes. A etapa inicial do `qcom-scm` tinha 11 versões ausentes. A revisão complementar recuperou as 11. O SCM agora coincide em 93/93 importações, 98/98 exportações e 132/132 funções em bytes. Treze importações vêm de fontes e 80 da tabela de diagnóstico. O firmware segue sem teste. O `qcom_glink` mantém a correção de limites. Sem teste no aparelho.

Dos 225 corpos de função, 202 coincidem em bytes brutos e 223 após normalizar destinos de desvios diretos. `fastrpc_device_ioctl` e `fastrpc_dspsignal_wait` ainda diferem. A auditoria de referências mais estrita também não resolve `init_module`. O runtime apresenta diferenças em código e nas relocações de alternativas e saltos. Dados e tabelas selecionados coincidem conforme o relatório. A equivalência integral permanece pendente.

A revisão recuperou as notificações de processos dinâmicos, a consulta de PIDs e o tratamento de sinal já recebido. O Kbuild habilita mem_buf e GLINK para o diagnóstico e prioriza o cabeçalho GLINK do fabricante. A diferença entre as duas funções e a ordem das operações precisam de revisão adicional. Nenhum módulo foi assinado, instalado ou testado no aparelho nesta rodada. Não carregar a candidata.

A espera de sinais coincidiu em 8.750 cenários ARM64 simulados, incluindo cancelamento, ausência de grupo, valores de tempo limite e estados após despertar. Os offsets da candidata foram conferidos em um objeto ARM64 compilado. Bloqueios, espera e conversão de tempo foram simulados. Concorrência real, tracepoints ativos e DSP seguem sem teste. O [relatório](../validation/fastrpc-adsprpc-source-20261231/signal-arm64.json) registra o escopo.

O `ioctl` também coincidiu em 480 cenários de erros e encerramento, 54 consultas de informações em cache e 40 falhas iniciais de comandos. As cópias de usuário e os serviços do kernel foram simulados. Consultas sem cache e outras operações bem-sucedidas ainda dependem de validação. O [relatório](../validation/fastrpc-adsprpc-source-20261231/ioctl-arm64.json) registra o escopo.

## English

The [candidate](../variants/nx809j-fastrpc-port/) combines pinned public OnePlus and OPPO SM8850 revisions. The [manifest](../variants/nx809j-fastrpc-port/sources.json) records URLs, hashes and adaptations. The [patch](../references/nx809j-fastrpc-source-review/fastrpc.patch) uses normalized line endings. Unmodified files retain their upstream bytes.

Two ARM64 builds produced identical SHA-256 hashes. All 184 import CRCs and three exports match stock. The 184 direct CRCs are source-generated, with 180 from kernel objects and four from providers. `mem_buf_dev` matches 104/104 import versions. Seven are source-generated and 97 use the stock diagnostic table. `gh_rm_drv` and the heap manager also match 85/85 and 19/19 versions. Their 13 and five source imports were generated from source. The initial `qcom-scm` stage had 11 missing versions. The supplemental review recovered all 11. SCM now matches 93/93 imports, 98/98 exports and 132/132 raw functions. Thirteen imports are source-generated and 80 use the diagnostic table. Firmware remains untested. `qcom_glink` retains its bounds correction. No device test.

Of 225 function bodies, 202 match raw bytes and 223 match after direct-branch normalization. `fastrpc_device_ioctl` and `fastrpc_dspsignal_wait` still differ. The stricter reference audit also leaves `init_module` unresolved. Runtime code, alternative relocations and jump relocations differ. Selected data and tables match as recorded in the report. Full equivalence remains unverified.

The review restored dynamic-process notifications, PID queries and handling of an already-signaled completion. Kbuild enables mem_buf and GLINK for diagnosis and prioritizes the vendor GLINK header. The remaining function differences and operation ordering require review. No signing, installation or device testing occurred in this round. Do not load the candidate.

Signal-wait behavior matched in 8,750 emulated ARM64 scenarios covering cancellation, missing groups, timeouts and post-wakeup states. Candidate offsets were checked against a compiled ARM64 layout object. Locks, waits and time conversion were mocked. Real concurrency, active tracepoints and DSP hardware remain untested. The [report](../validation/fastrpc-adsprpc-source-20261231/signal-arm64.json) records the scope.

The `ioctl` matched in 480 error and teardown scenarios, 54 cached information queries and 40 early command failures. User copies and kernel services were modeled. Uncached queries and other successful operations remain untested. The [report](../validation/fastrpc-adsprpc-source-20261231/ioctl-arm64.json) records the scope.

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
