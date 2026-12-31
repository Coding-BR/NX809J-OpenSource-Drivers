# zlog_test e zlog_common · revisão protegida / Protected review

**Estado / Status** · O provedor e o consumidor corrigido passaram no teste funcional limitado no NX809J. A equivalência integral continua sem comprovação. / The provider and corrected consumer passed the scoped NX809J functional test. Full equivalence remains unproven.

## Resultado / Results

- [zlog_test](../variants/protected/zlog_test/) mantém os cinco descritores, as tarefas e a interface de ativação. Serializa mudanças de estado, desfaz registros parciais, cancela tarefas antes de liberar recursos e remove o callback do provedor protegido. / The protected variant serializes state changes, unwinds partial registration, cancels work and unregisters its owned callback.
- [zlog_common](../variants/protected/zlog_common/) acrescenta um registro com rejeição de duplicatas, impede reutilização de um cliente durante a retirada e aguarda callbacks em andamento com SRCU. O registro legado mantém o comportamento de retornar o cliente existente. Os chamadores não podem desregistrar de dentro de um callback ZLOG. / The protected registration rejects duplicates, and removal waits for in-flight callbacks. Unregister must not be called from a ZLOG callback.
- Duas compilações ARM64 independentes produziram arquivos idênticos. Os cinco CRCs exportados legados de `zlog_common` coincidem com o original, sem edição dos metadados. Os CRCs de importação dos três módulos coincidem com a tabela diagnóstica usada no build. Os prefixos KCFI compartilhados coincidem em 12 funções de `zlog_common` e 11 de `zlog_test`. / Two independent builds matched. All five legacy export CRCs and the shared KCFI prefixes matched.
- O código executável e as relocações diferem do original. As mudanças de ciclo de vida são intencionais. A comparação não comprova equivalência funcional completa. / Executable sections and relocations differ. Lifecycle changes are intentional and full functional equivalence remains unproven.
- Cinco execuções QEMU com quatro CPUs cada passaram. Cada execução testou cinco falhas de alocação, uma colisão de registro, retirada com callback em andamento, entrega de registros e dez ciclos de ativação, desativação e descarga com escrita concorrente. O kernel genérico usa CFI e modversions. A injeção de falhas e o substituto do gravador de logs existem apenas no ambiente de teste. / The generic kernel test uses a test-only allocation hook and a stub log writer.

[Resumo verificável](../validation/zlog-protected-review/summary.json) · [Versões](../validation/zlog-protected-review/zlog_test-compare_module_versions.json) · [Runtime](../validation/zlog-protected-review/zlog_test-compare_module_runtime.json) · [KCFI](../validation/zlog-protected-review/zlog_common-compare_module_kcfi.json)

## Ordem de integração / Integration order

1. Confirmar no aparelho a identidade do `zte_misc` protegido e suas exportações `zte_misc_register_owned` e `zte_misc_unregister_owned`. O código depende dessas interfaces. / Verify the protected `zte_misc` and its exports on the device.
2. Preparar e validar o par de imagens do novo `zlog_common` com recuperação verificada. O provedor tem consumidores ativos e não oferece descarga. A troca exige reinício. / Prepare the provider image pair with verified recovery. The provider has active consumers and cannot be unloaded.
3. O provedor foi instalado com autorização e passou na verificação de boot, identidade e consumidores. / The authorized provider trial passed boot, identity and holder checks.
4. O primeiro ensaio de `zlog_test` falhou no carregamento e foi revertido. O consumidor corrigido usa os CRCs do `zte_misc` instalado. O novo ensaio confirmou ativação, processamento dos cinco clientes e desativação. / The corrected consumer passed the authorized activation, five-client processing and disable test.

O ADB não detectou o telefone nesta revisão. O slot, a recuperação e os hashes atuais precisam de nova coleta. Nenhuma partição foi gravada. / ADB did not detect the phone during this review. Current slot, recovery and partition hashes need a fresh check.

## Fontes e limites / Sources and limits

A base foi a [reconstrução local de zlog_test](../drivers/zlog_test/), a [de zlog_common](../drivers/zlog_common/) e a [análise do ELF](../references/nx809j-zlog-test/SOURCE.md). O cabeçalho protegido recupera os nomes e tipos da revisão local que reproduziu os CRCs, preservando os deslocamentos verificados na compilação do alvo. As assinaturas continuam inferidas. / The protected header uses the earlier local type definitions that reproduced the CRCs, with target layout assertions retained.

A documentação foi consultada para os mecanismos de sincronização. Nenhum código foi copiado desses arquivos. / Documentation was reviewed for synchronization semantics. No code was copied from these files.

| Arquivo local na árvore do kernel / Local kernel file | Referência / Reference | SHA-256 |
|---|---|---|
| `Documentation/RCU/whatisRCU.rst` | [Linux v6.12](https://github.com/torvalds/linux/blob/v6.12/Documentation/RCU/whatisRCU.rst) | `52e048324638f14157e5e92c4b468f30b4a1d02c6837cce467d4bb18c522ee3a` |
| `Documentation/RCU/Design/Requirements/Requirements.rst` | [Linux v6.12](https://github.com/torvalds/linux/blob/v6.12/Documentation/RCU/Design/Requirements/Requirements.rst) | `e7a6695e74869a468f21ade8eac7e947dc4509631e193a00fd4ea0705640df88` |
| `Documentation/core-api/workqueue.rst` | [Linux v6.12](https://github.com/torvalds/linux/blob/v6.12/Documentation/core-api/workqueue.rst) | `c406ea880503a459a44d5152f13f058f31ccd55f70cbd59cc772d7d812cb8145` |

Os arquivos de documentação foram consultados na árvore local do kernel Android 6.12.23, em `~/.cache/nx809j-ramdisk-recovery-20261229/kernel-source/`. Os links indicam a documentação Linux correspondente, e os hashes identificam as cópias locais consultadas. A licença segue os avisos da árvore Linux. As variantes e os testes locais usam GPL-2.0-only. Os hashes de cada fonte local estão no resumo. / Hashes identify the local copies reviewed.

## Reproduzir / Reproduce

Use saídas novas e uma árvore preparada para o NX809J. A tabela diagnóstica deve conter CRCs verificados do kernel e dos provedores. / Use new output directories and a prepared NX809J tree with verified diagnostic symbols.

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/nx809j-build \
BASE_SYMVERS=/path/diagnostic.symvers INSTALLED_ZTE_MISC=/path/installed/zte_misc.ko OUT=/tmp/new-zlog-build \
bash tools/build_zlog_protected_review.sh

KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/generic-arm64-build \
OUT=/tmp/new-zlog-qemu QEMU_RUNS=5 bash tools/run_zlog_protected_qemu.sh
~~~

Para o kernel genérico, use `ZLOG=1 HARDENED=1` com `tools/build_zte_qemu_kernel.sh`. O teste genérico desativa apenas as asserções de layout específicas do alvo na cópia temporária e injeta falhas nessa cópia. As compilações NX809J mantêm as asserções. O teste não reproduz AVB, hardware ou a configuração completa do fabricante. / The guest does not reproduce AVB, hardware or the full vendor configuration.

## Ensaio no aparelho / Device trial

[Resultados e recuperação](zlog-protected-device-trial.md) · [Evidência das imagens](../validation/zlog-protected-review/image-preflight.json)

A compilação deve usar `INSTALLED_ZTE_MISC` com o módulo extraído do aparelho. O script compara suas exportações com as da compilação antes de vincular os consumidores. A opção `KBUILD_GENDWARFKSYMS_STABLE` alterou os CRCs das novas funções e foi removida. / The build compares the installed provider exports before linking consumers. Stable mode changed the new function CRCs and was removed.
