# smmu_proxy_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Correspondência offline com 28/38 CRCs de provedores compilados do kernel.** O módulo PVM encaminha operações de mapeamento SMMU entre ambientes virtuais. As 11/11 funções coincidem em bytes, assim como os 38/38 CRCs de importação e as 2/2 exportações. As seções e relocações comparadas coincidem. Dez verificações simuladas de mensagens passaram. A assinatura PKCS#7 Coding-BR do artefato anterior foi verificada. O novo candidato desta revisão foi compilado sem assinatura.

A instrução original passa `0x10a` a `gh_msgq_register`. O cabeçalho externo usava outro valor. A correção local reproduziu a função original. O CRC de `get_client_env_object` coincide com a exportação de `smcinvoke_dlkm`. Os nomes das dependências coincidem após atribuição de símbolos na tabela de compilação. A propriedade dos símbolos de memória, fila Gunyah e DMA foi inferida das dependências originais. A comparação adicional confirmou 28 CRCs a partir de objetos compilados do kernel e um CRC no binário original de `smcinvoke_dlkm`. Os nove restantes ainda carecem de verificação independente e correspondem a interfaces específicas de Gunyah, memória e DMA. A propriedade dos provedores específicos continua inferida. [Comparação por símbolo](../validation/smmu-proxy-source-provider-abis.json).

O prefixo de release de `vermagic` difere. A compilação usou a tabela diagnóstica e não gerou BTF por falta de `vmlinux`. Aceitação pelo kernel e comunicação entre VMs permanecem sem teste. Nenhuma instalação ou gravação no aparelho foi feita.

[Fontes](../references/nx809j-smmu-proxy/SOURCE.md) · [Código](../drivers/smmu_proxy_dlkm/) · [Auditoria](../validation/smmu-proxy-dlkm-candidate.json) · [Fila e SMC](../validation/smmu-proxy-dlkm-abi.json) · [Funções](../validation/smmu-proxy-dlkm-function-comparison.json) · [Seções](../validation/smmu-proxy-dlkm-runtime-comparison.json) · [Certificado](../certificates/coding-br-smmu-proxy-dlkm.pem)

## English

**Offline match with 28/38 CRCs from compiled kernel providers.** The PVM module forwards SMMU mapping operations between virtual environments. All 11 functions match in bytes, as do all 38 import CRCs and both exports. Compared sections and relocations match. Ten simulated message checks passed. The previous artifact’s local Coding-BR PKCS#7 signature was verified. The new candidate in this review was built unsigned.

The original instruction passes `0x10a` to `gh_msgq_register`. The external header used another value. The local correction reproduced the original function. The `get_client_env_object` CRC matches the `smcinvoke_dlkm` export. Dependency names match after symbol ownership was assigned in the build table. Memory, Gunyah queue and DMA symbol ownership was inferred from stock dependencies. An additional comparison confirmed 28 CRCs from compiled kernel objects and one from the original `smcinvoke_dlkm` binary. The remaining nine lack independent verification and cover Gunyah, memory and DMA interfaces. Ownership of the specific providers remains inferred. [Per-symbol comparison](../validation/smmu-proxy-source-provider-abis.json).

The `vermagic` release prefix differs. The build used the diagnostic symbol table and skipped BTF because `vmlinux` was unavailable. Kernel acceptance and inter-VM communication remain untested. No installation or device write was performed.

[Sources](../references/nx809j-smmu-proxy/SOURCE.md) · [Code](../drivers/smmu_proxy_dlkm/) · [Audit](../validation/smmu-proxy-dlkm-candidate.json) · [Queue and SMC](../validation/smmu-proxy-dlkm-abi.json) · [Functions](../validation/smmu-proxy-dlkm-function-comparison.json) · [Sections](../validation/smmu-proxy-dlkm-runtime-comparison.json) · [Certificate](../certificates/coding-br-smmu-proxy-dlkm.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/smmu_proxy_dlkm.ko SMCINVOKE_PROVIDER=/path/smcinvoke_dlkm.ko \
OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_smmu_proxy_dlkm.sh
~~~

Use Android Clang 19 r536225, an ARM64 kernel build tree and Python with pyelftools. The script builds and compares locally.

### Pesquisa adicional / Additional research

A árvore de arquivos do [OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/4c03af1d6d462b9573a7a9f85b983c6bae49497a) foi consultada por nomes de arquivos relacionados a `gh_msgq`, `mem_buf` e `qti_smmu_proxy_register`. A busca não encontrou arquivos C ou H com esses nomes. Isso não exclui implementações em arquivos com outros nomes.

The [OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8850/tree/4c03af1d6d462b9573a7a9f85b983c6bae49497a) file tree was checked for filenames related to `gh_msgq`, `mem_buf` and `qti_smmu_proxy_register`. No matching C or H filenames were found. Implementations under other filenames remain possible.

Para repetir a comparação com os relatórios de provedores compilados, passe `SOURCE_VERIFIED=/path/kernel-provider-batch-abis.json` e `GENERIC_SOURCE_VERIFIED=/path/smmu-generic-kernel-provider-abis.json` ao script de compilação. Use o script abaixo com o candidato resultante.

To repeat the comparison with the compiled-provider reports, pass `SOURCE_VERIFIED=/path/kernel-provider-batch-abis.json` and `GENERIC_SOURCE_VERIFIED=/path/smmu-generic-kernel-provider-abis.json` to the build script. Use the following script with the resulting candidate.

~~~sh
python3 tools/review_smmu_proxy_provider_abis.py \
  --stock /path/smmu_proxy_dlkm.ko --candidate /path/candidate.ko \
  --smcinvoke /path/smcinvoke_dlkm.ko \
  --source-report validation/kernel-provider-batch-abis.json \
  --source-report validation/smmu-generic-kernel-provider-abis.json \
  --output /path/new-report.json
~~~

O lote adicional compila quatro fontes C e três fontes ARM64 em assembly. Para assembly, o Kbuild gera um objeto C de tipos para `gendwarfksyms`. A compilação serial evita uma disputa entre tarefas recursivas observada durante a reprodução. As [fontes e hashes](../references/nx809j-smmu-generic-providers/sources.json) e os [sete CRCs](../validation/smmu-generic-kernel-provider-abis.json) estão registrados.

The additional batch builds four C sources and three ARM64 assembly sources. For assembly, Kbuild generates a C type-probe object for `gendwarfksyms`. Serial compilation avoids a race between recursive build jobs observed during reproduction. The [sources and hashes](../references/nx809j-smmu-generic-providers/sources.json) and [seven CRCs](../validation/smmu-generic-kernel-provider-abis.json) are recorded.

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/prepared-build \
STOCK=/path/smmu_proxy_dlkm.ko OUT=/path/new-generic-build \
bash tools/build_smmu_generic_providers.sh
~~~

Os nove símbolos pendentes são `gh_msgq_{recv,register,send,unregister}`, `mem_buf_dma_buf_exclusive_owner`, `mem_buf_dma_buf_get_memparcel_hdl`, `mem_buf_dma_buf_set_destructor`, `mem_buf_lend` e `qti_smmu_proxy_register_callbacks`. A correspondência dos CRCs diagnósticos não comprova a implementação desses provedores.

The nine pending symbols are `gh_msgq_{recv,register,send,unregister}`, `mem_buf_dma_buf_exclusive_owner`, `mem_buf_dma_buf_get_memparcel_hdl`, `mem_buf_dma_buf_set_destructor`, `mem_buf_lend` and `qti_smmu_proxy_register_callbacks`. Matching diagnostic CRCs does not establish the implementation of these providers.
