# smmu_proxy_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](smmu-proxy-dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato verificado offline.** As 11/11 funções e as seções comparadas coincidem com o original. Os 38/38 CRCs de importação e os 2/2 de exportação coincidem. Dez testes simulados passaram.

A origem dos CRCs de importação foi conferida separadamente. São 28 de objetos do kernel compilados, nove de três arquivos provedores SM8850 compilados e um de smcinvoke_dlkm original. Os nove CRCs específicos também coincidem com os binários originais gh_msgq, mem_buf_dev e qcom_dma_heaps do snapshot de vendor_boot. Seus hashes e a lista de símbolos estão no [registro de propriedade](../validation/smmu-stock-provider-ownership.json).

O código usa o identificador de fila 0x10a observado na instrução original. O candidato desta revisão foi compilado sem assinatura, com prefixo de release de vermagic diferente e sem BTF por falta de vmlinux. A assinatura Coding-BR do artefato anterior foi verificada. Aceitação pelo kernel e comunicação entre VMs seguem sem teste. Nenhuma instalação ou gravação no aparelho foi feita.

[Fontes do proxy](../references/nx809j-smmu-proxy/SOURCE.md) · [Código](../drivers/smmu_proxy_dlkm/) · [CRCs por símbolo](../validation/smmu-proxy-source-provider-abis.json) · [Provedores SM8850](sm8850-vendor-provider-batch.md) · [Funções](../validation/smmu-proxy-dlkm-function-comparison.json) · [Seções](../validation/smmu-proxy-dlkm-runtime-comparison.json)

## English

**Offline-verified candidate.** All 11 functions and compared sections match the original. All 38 import CRCs and both export CRCs match. Ten simulated tests passed.

Import CRC provenance was checked separately. Twenty-eight come from compiled kernel objects, nine from three compiled SM8850 provider files and one from the original smcinvoke_dlkm. The nine specialized CRCs also match the original gh_msgq, mem_buf_dev and qcom_dma_heaps binaries in the vendor_boot snapshot. The [ownership record](../validation/smmu-stock-provider-ownership.json) lists hashes and symbols.

The proxy uses queue identifier 0x10a observed in the original instruction. This review's candidate was built unsigned, with a different vermagic release prefix and without BTF because vmlinux was unavailable. The previous artifact's Coding-BR signature was verified. Kernel acceptance and inter-VM communication remain untested. No device installation or write was performed.

[Proxy sources](../references/nx809j-smmu-proxy/SOURCE.md) · [Code](../drivers/smmu_proxy_dlkm/) · [Per-symbol CRCs](../validation/smmu-proxy-source-provider-abis.json) · [SM8850 providers](sm8850-vendor-provider-batch.md) · [Functions](../validation/smmu-proxy-dlkm-function-comparison.json) · [Sections](../validation/smmu-proxy-dlkm-runtime-comparison.json)

## Reproduzir / Reproduce

Use Android Clang 19 r536225, a prepared ARM64 kernel build tree and Python with pyelftools. The commands compile locally. The vendor_boot directory and manifest must be the matching NX809J snapshot.

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/smmu_proxy_dlkm.ko SMCINVOKE_PROVIDER=/path/smcinvoke_dlkm.ko \
SOURCE_VERIFIED=/path/kernel-provider-batch-abis.json \
GENERIC_SOURCE_VERIFIED=/path/smmu-generic-kernel-provider-abis.json \
SPECIFIC_SOURCE_VERIFIED=/path/sm8850-vendor-provider-batch-abis.json \
STOCK_VENDOR_BOOT=/path/full_vendor_boot STOCK_VENDOR_BOOT_MANIFEST=/path/FULL_VENDOR_BOOT_MANIFEST.json \
OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python bash tools/build_smmu_proxy_dlkm.sh
~~~

Without the optional stock snapshot, the build falls back to inferred dependency names. The source-backed and stock CRC comparisons are recorded independently of runtime testing. / Sem o snapshot opcional, a compilação usa nomes de dependências inferidos. As comparações de CRC são registradas separadamente dos testes em execução.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-smmu-proxy-dlkm-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.

## Sondagem adicional SMInvoke / Additional SMInvoke probe

A [sondagem de tipo](../validation/smcinvoke-type-probe.json) reproduziu o CRC
`0x700f95f3` de `get_client_env_object` usando a declaração e os cabeçalhos
fixados. O consumidor e o provedor original têm o mesmo CRC. Os 37 outros
CRCs têm evidência de objetos compilados no [relatório anterior](../validation/smmu-proxy-source-provider-abis.json).
A implementação completa de SMInvoke continua sem validação. A sondagem
contém uma função vazia e nunca deve ser carregada.

Duas compilações locais idênticas do proxy passaram na
[comparação de execução](../validation/smmu-proxy-source-runtime.json) e nos
[38 CRCs de importação e dois de exportação](../validation/smmu-proxy-source-versions.json).
A nova candidata está sem assinatura e não foi instalada nesta rodada.

The [type probe](../validation/smcinvoke-type-probe.json) reproduced the
stock CRC for `get_client_env_object`. All 38 import CRCs have evidence from
source-built objects or the type probe. The full SMInvoke implementation
remains unverified. The stub must never be loaded. Two clean proxy builds
were identical and passed the recorded runtime and version comparisons.
The new candidate was unsigned and was not installed.

[Fontes da sondagem / Probe sources](../references/nx809j-smcinvoke-type-probe/sources.json) ·
[Resumo / Summary](../validation/smmu-proxy-source-audit-candidate.json)

Para repetir a sondagem, execute [build_smcinvoke_type_probe.sh](../tools/build_smcinvoke_type_probe.sh)
com `KERNEL_SOURCE`, `KERNEL_OUT`, `SECURE_SOURCE`, `STOCK_DIR` e `OUT`
definidos. `SECURE_SOURCE` aponta para `vendor/qcom/opensource/securemsm-kernel`.
Use uma saída nova. / Use a new output directory and the prepared Android
compiler. The script never loads the probe.
