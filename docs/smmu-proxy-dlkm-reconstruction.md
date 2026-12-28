# smmu_proxy_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Correspondência offline com revisão de provedores pendente.** O módulo PVM encaminha operações de mapeamento SMMU entre ambientes virtuais. As 11/11 funções coincidem em bytes, assim como os 38/38 CRCs de importação e as 2/2 exportações. As seções e relocações comparadas coincidem. Dez verificações simuladas de mensagens passaram. A assinatura PKCS#7 Coding-BR foi verificada.

A instrução original passa `0x10a` a `gh_msgq_register`. O cabeçalho externo usava outro valor. A correção local reproduziu a função original. O CRC de `get_client_env_object` coincide com a exportação de `smcinvoke_dlkm`. Os nomes das dependências coincidem após atribuição de símbolos na tabela de compilação. A propriedade dos símbolos de memória, fila Gunyah e DMA foi inferida das dependências originais. Os binários desses provedores ainda precisam ser conferidos.

O prefixo de release de `vermagic` difere. A compilação usou a tabela diagnóstica e não gerou BTF por falta de `vmlinux`. Aceitação pelo kernel e comunicação entre VMs permanecem sem teste. Nenhuma instalação ou gravação no aparelho foi feita.

[Fontes](../references/nx809j-smmu-proxy/SOURCE.md) · [Código](../drivers/smmu_proxy_dlkm/) · [Auditoria](../validation/smmu-proxy-dlkm-candidate.json) · [Fila e SMC](../validation/smmu-proxy-dlkm-abi.json) · [Funções](../validation/smmu-proxy-dlkm-function-comparison.json) · [Seções](../validation/smmu-proxy-dlkm-runtime-comparison.json) · [Certificado](../certificates/coding-br-smmu-proxy-dlkm.pem)

## English

**Offline match with provider review pending.** The PVM module forwards SMMU mapping operations between virtual environments. All 11 functions match in bytes, as do all 38 import CRCs and both exports. Compared sections and relocations match. Ten simulated message checks passed. The local Coding-BR PKCS#7 signature was verified.

The original instruction passes `0x10a` to `gh_msgq_register`. The external header used another value. The local correction reproduced the original function. The `get_client_env_object` CRC matches the `smcinvoke_dlkm` export. Dependency names match after symbol ownership was assigned in the build table. Memory, Gunyah queue and DMA symbol ownership was inferred from stock dependencies. Those provider binaries still need verification.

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
