# FastRPC · revisão offline / offline review

## Português

O [código candidato](../variants/nx809j-fastrpc-port/) combina revisões públicas OnePlus e OPPO para SM8850. O [manifesto](../variants/nx809j-fastrpc-port/sources.json) fixa URLs, hashes e adaptações. O [patch](../references/nx809j-fastrpc-source-review/fastrpc.patch) registra as alterações em texto com finais de linha normalizados. As demais fontes preservam os bytes originais.

Duas compilações ARM64 produziram o mesmo SHA-256. Os 184 CRCs de importação e as três exportações coincidem com o módulo original. **As importações usam a tabela original de diagnóstico.** Ainda falta reconstruir e validar os provedores transitivos e substituir a tabela por CRCs gerados de fontes.

Dos 225 corpos de função, 202 coincidem em bytes brutos e 223 após normalizar destinos de desvios diretos. `fastrpc_device_ioctl` e `fastrpc_dspsignal_wait` ainda diferem. A auditoria de referências mais estrita também não resolve `init_module`. O runtime apresenta diferenças em código e nas relocações de alternativas e saltos. Dados e tabelas selecionados coincidem conforme o relatório. A equivalência integral permanece pendente.

A revisão recuperou as notificações de processos dinâmicos, a consulta de PIDs e o tratamento de sinal já recebido. O Kbuild habilita mem_buf e GLINK para o diagnóstico e prioriza o cabeçalho GLINK do fabricante. A diferença entre as duas funções e a ordem das operações precisam de revisão adicional. Nenhum módulo foi assinado, instalado ou testado no aparelho nesta rodada. Não carregar a candidata.

## English

The [candidate](../variants/nx809j-fastrpc-port/) combines pinned public OnePlus and OPPO SM8850 revisions. The [manifest](../variants/nx809j-fastrpc-port/sources.json) records URLs, hashes and adaptations. The [patch](../references/nx809j-fastrpc-source-review/fastrpc.patch) uses normalized line endings. Unmodified files retain their upstream bytes.

Two ARM64 builds produced identical SHA-256 hashes. All 184 import CRCs and three exports match stock. **Imports use the stock diagnostic table.** Transitive providers still need source reconstruction and validation before replacing that table.

Of 225 function bodies, 202 match raw bytes and 223 match after direct-branch normalization. `fastrpc_device_ioctl` and `fastrpc_dspsignal_wait` still differ. The stricter reference audit also leaves `init_module` unresolved. Runtime code, alternative relocations and jump relocations differ. Selected data and tables match as recorded in the report. Full equivalence remains unverified.

The review restored dynamic-process notifications, PID queries and handling of an already-signaled completion. Kbuild enables mem_buf and GLINK for diagnosis and prioritizes the vendor GLINK header. The remaining function differences and operation ordering require review. No signing, installation or device testing occurred in this round. Do not load the candidate.

## Evidências e reprodução / Evidence and reproduction

[Build](../validation/fastrpc-adsprpc-20261231/build-report.json) · [Desvios / Branches](../validation/fastrpc-adsprpc-20261231/branches.json) · [Funções / Functions](../validation/fastrpc-adsprpc-20261231/functions.json) · [Runtime](../validation/fastrpc-adsprpc-20261231/runtime.json)

Use Clang ARM64 no PATH, Python com pyelftools, modprobe e um diretório isolado de saída do kernel com a configuração fixada no manifesto. Use an isolated prepared kernel output directory and a new output path without spaces or parentheses. O comando grava somente arquivos locais de compilação. The command writes local build files only.

~~~sh
python3 tools/build_fastrpc_source_review.py \
  --kernel "$KERNEL_SOURCE" --kernel-out "$ISOLATED_KERNEL_OUT" \
  --stock "$STOCK_DIR/frpc-adsprpc.ko" \
  --stock-symvers "$STOCK_DIAGNOSTIC_SYMVERS" --output "$NEW_DIR/fastrpc"
~~~

Fontes utilizadas / Sources used

- [OnePlus FastRPC, revisão inicial / initial revision](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/7122d08fa2f3dc5e6f3da61fde10b596d7b61aea/vendor/qcom/opensource/dsp-kernel)
- [OnePlus FastRPC, cabeçalhos e transporte / headers and transport](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/4c03af1d6d462b9573a7a9f85b983c6bae49497a/vendor/qcom/opensource/dsp-kernel)
- [OPPO FastRPC, sysfs e ciclo de vida / sysfs and lifecycle](https://github.com/oppo-source/android_kernel_modules_and_devicetree_oppo_sm8850/tree/9c00d76025550b3e60b25ea1e210cf3160540f6c/vendor/qcom/opensource/dsp-kernel)
- [Linux 6.12, módulos externos / external modules](https://docs.kernel.org/6.12/kbuild/modules.html)
