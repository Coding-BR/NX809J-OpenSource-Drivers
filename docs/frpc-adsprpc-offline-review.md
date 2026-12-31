# FastRPC · revisão offline / offline review

## Português

O [código candidato](../variants/nx809j-fastrpc-port/) combina revisões públicas OnePlus e OPPO para SM8850. O [manifesto](../variants/nx809j-fastrpc-port/sources.json) fixa URLs, hashes e adaptações. O [patch](../references/nx809j-fastrpc-source-review/fastrpc.patch) registra as alterações em texto com finais de linha normalizados. As demais fontes preservam os bytes originais.

Duas compilações ARM64 produziram o mesmo SHA-256. Os 184 CRCs de importação e as três exportações coincidem com o módulo original. **Os 184 CRCs diretos são gerados de fontes.** São 180 do kernel e quatro de dois provedores. O `mem_buf_dev` recompila com 104/104 versões de importação coincidentes. Sete vêm de fontes de XArray, Gunyah e do gerenciador de heap. As outras 97 usam a tabela original de diagnóstico. Os provedores Gunyah ainda têm importações sem resolução. O `qcom_glink` mantém sua correção de limites. A cadeia completa segue pendente.

Dos 225 corpos de função, 202 coincidem em bytes brutos e 223 após normalizar destinos de desvios diretos. `fastrpc_device_ioctl` e `fastrpc_dspsignal_wait` ainda diferem. A auditoria de referências mais estrita também não resolve `init_module`. O runtime apresenta diferenças em código e nas relocações de alternativas e saltos. Dados e tabelas selecionados coincidem conforme o relatório. A equivalência integral permanece pendente.

A revisão recuperou as notificações de processos dinâmicos, a consulta de PIDs e o tratamento de sinal já recebido. O Kbuild habilita mem_buf e GLINK para o diagnóstico e prioriza o cabeçalho GLINK do fabricante. A diferença entre as duas funções e a ordem das operações precisam de revisão adicional. Nenhum módulo foi assinado, instalado ou testado no aparelho nesta rodada. Não carregar a candidata.

A espera de sinais coincidiu em 8.750 cenários ARM64 simulados, incluindo cancelamento, ausência de grupo, valores de tempo limite e estados após despertar. Os offsets da candidata foram conferidos em um objeto ARM64 compilado. Bloqueios, espera e conversão de tempo foram simulados. Concorrência real, tracepoints ativos e DSP seguem sem teste. O [relatório](../validation/fastrpc-adsprpc-source-20261231/signal-arm64.json) registra o escopo.

O `ioctl` também coincidiu em 480 cenários de erros e encerramento e 54 consultas de informações em cache. As cópias de usuário e os serviços do kernel foram simulados. Consultas sem cache e outras operações bem-sucedidas ainda dependem de validação. O [relatório](../validation/fastrpc-adsprpc-source-20261231/ioctl-arm64.json) registra o escopo.

## English

The [candidate](../variants/nx809j-fastrpc-port/) combines pinned public OnePlus and OPPO SM8850 revisions. The [manifest](../variants/nx809j-fastrpc-port/sources.json) records URLs, hashes and adaptations. The [patch](../references/nx809j-fastrpc-source-review/fastrpc.patch) uses normalized line endings. Unmodified files retain their upstream bytes.

Two ARM64 builds produced identical SHA-256 hashes. All 184 import CRCs and three exports match stock. **All 184 direct CRCs are source-generated.** 180 come from kernel objects and four from two providers. `mem_buf_dev` builds with 104/104 matching import versions. Seven come from source-built XArray, Gunyah and heap providers. The other 97 use the stock diagnostic table. The Gunyah providers still have unresolved imports. `qcom_glink` retains its bounds correction. The complete chain remains pending.

Of 225 function bodies, 202 match raw bytes and 223 match after direct-branch normalization. `fastrpc_device_ioctl` and `fastrpc_dspsignal_wait` still differ. The stricter reference audit also leaves `init_module` unresolved. Runtime code, alternative relocations and jump relocations differ. Selected data and tables match as recorded in the report. Full equivalence remains unverified.

The review restored dynamic-process notifications, PID queries and handling of an already-signaled completion. Kbuild enables mem_buf and GLINK for diagnosis and prioritizes the vendor GLINK header. The remaining function differences and operation ordering require review. No signing, installation or device testing occurred in this round. Do not load the candidate.

Signal-wait behavior matched in 8,750 emulated ARM64 scenarios covering cancellation, missing groups, timeouts and post-wakeup states. Candidate offsets were checked against a compiled ARM64 layout object. Locks, waits and time conversion were mocked. Real concurrency, active tracepoints and DSP hardware remain untested. The [report](../validation/fastrpc-adsprpc-source-20261231/signal-arm64.json) records the scope.

The `ioctl` matched in 480 error and teardown scenarios and 54 cached information queries. User copies and kernel services were modeled. Uncached queries and other successful operations remain untested. The [report](../validation/fastrpc-adsprpc-source-20261231/ioctl-arm64.json) records the scope.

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

python3 tools/build_fastrpc_source_providers.py \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock-dir "$STOCK_DIR" --stock-symvers "$STOCK_DIAGNOSTIC_SYMVERS" \
  --kernel-crcs "$NEW_DIR/kernel-crcs.symvers" --xarray-crcs "$NEW_DIR/xarray-crcs.symvers" \
  --output "$NEW_DIR/providers"

python3 tools/build_fastrpc_source_review.py \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/frpc-adsprpc.ko" --stock-symvers "$STOCK_DIAGNOSTIC_SYMVERS" \
  --source-symvers "$NEW_DIR/providers/source-providers.symvers" \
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

O diretório de saída do kernel deve ser isolado e gravável. A tabela de diagnóstico serve apenas às dependências transitivas dos provedores. O [relatório de origem dos CRCs](../validation/fastrpc-adsprpc-source-20261231/source-abi.json) registra os símbolos não resolvidos. / Use a writable isolated kernel output directory. Stock diagnostic CRCs are used for the providers’ transitive imports.

Fontes utilizadas / Sources used

- [OnePlus FastRPC, revisão inicial / initial revision](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/7122d08fa2f3dc5e6f3da61fde10b596d7b61aea/vendor/qcom/opensource/dsp-kernel)
- [OnePlus FastRPC, cabeçalhos e transporte / headers and transport](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/dsp-kernel)
- [OPPO FastRPC, sysfs e ciclo de vida / sysfs and lifecycle](https://github.com/oppo-source/android_kernel_modules_and_devicetree_oppo_sm8850/tree/9c00d76025550b3e60b25ea1e210cf3160540f6c/vendor/qcom/opensource/dsp-kernel)
- [Linux 6.12, módulos externos / external modules](https://docs.kernel.org/6.12/kbuild/modules.html)
