# ipam · reconstrução parcial / Partial reconstruction

## Português

**Objeto ARM64 compilado em diagnóstico.** A fonte OnePlus SM8750 gerou `ipam.o` em duas compilações limpas com bytes idênticos no mesmo diretório. A comparação encontrou 891 nomes de funções com bytes brutos iguais entre 1.842 nomes comuns. São 1.865 nomes no original e 1.843 no objeto. A comparação ainda não normaliza relocações. Dos 293 nomes exportados pelo original, 291 aparecem no objeto.

Faltam `ipa3_get_outstanding_buffers_wdi3` e `ipa_wdi_get_outstanding_buffers`. A fonte Redwood contém implementações para ambos em [`ipa_wdi3_i.c`](https://github.com/xiaomi-sm7325-devs/redwood-7.3-modules/blob/58e4e3809fe3faa2ee6095ac7ed1b1f9c4d630c3/dataipa/drivers/platform/msm/ipa/ipa_v3/ipa_wdi3_i.c) e [`ipa_wdi3.c`](https://github.com/xiaomi-sm7325-devs/redwood-7.3-modules/blob/58e4e3809fe3faa2ee6095ac7ed1b1f9c4d630c3/dataipa/drivers/platform/msm/ipa/ipa_clients/ipa_wdi3.c). A integração dessas funções ainda requer conferir estruturas, chamadas e CRCs. A tentativa de compilar a árvore Redwood completa encontrou diferenças nas APIs do kernel e nos cabeçalhos USB.

A compilação SM8750 usou cabeçalhos de diagnóstico de outras versões. O [patch](../references/nx809j-ipam-source-review/kernel-api-compat.patch) adapta duas chamadas de trace e o retorno do callback de remoção à API 6.12. A compilação também inclui os cabeçalhos SCM e vmalloc e permite avisos de comparação de enums, parâmetro não usado e deslocamento. Cinco avisos foram emitidos. Essas escolhas exigem revisão antes de qualquer uso.

As duas funções WDI da fonte Redwood também foram compiladas isoladamente duas vezes. Os tamanhos coincidem com o original, 296 e 684 bytes. A comparação de palavras e relocações encontrou 6 e 12 diferenças, respectivamente. A comparação inclui valores imediatos de offsets e números de linha. Os dois CRCs de exportação gerados e os prefixos KCFI coincidem com o original. A integração ao `ipam` permanece pendente. [ABI](../validation/ipam-source-review/wdi-abi.json) · [Interna](../validation/ipam-source-review/wdi-internal-functions.json) · [Cliente](../validation/ipam-source-review/wdi-client-functions.json).

O objeto contém diferenças de código e não foi ligado como módulo `.ko`. Os CRCs, KCFI, dados, dependências, comportamento e integração permanecem pendentes. Nenhum telefone foi acessado.

[Fontes e hashes](../references/nx809j-ipam-source-review/sources.json) · [Resumo](../validation/ipam-source-review/report.json) · [Nomes divergentes](../validation/ipam-source-review/functions.json)

## English

**Diagnostic ARM64 object built.** OnePlus SM8750 source produced `ipam.o` in two clean builds with identical bytes in the same directory. Of 1,842 shared function names, 891 have matching raw bytes. Stock has 1,865 names and the object has 1,843. Relocations remain unnormalized. The object contains 291 of 293 stock export names.

Two WDI exports are missing. Redwood provides source leads for both, linked above. Their layouts, calls and CRCs still need checking. A full Redwood tree build encountered kernel API and USB header differences.

The SM8750 build used diagnostic headers from other versions. The patch adapts two trace calls and the removal callback return type to Linux 6.12. The build also includes SCM and vmalloc headers and allows selected compiler warnings. Five warnings were emitted. These choices require review before use.

Both Redwood WDI functions were also built separately twice. Their sizes match stock at 296 and 684 bytes. The word and relocation comparison found 6 and 12 differences, including offsets and source-line values. Both source-generated export CRCs and KCFI prefixes match stock. Integration into `ipam` remains pending.

The object still differs and no `.ko` was linked. CRCs, KCFI, data, dependencies, behavior and integration remain unverified. No phone was accessed.

## Reprodução / Reproduction

Set `SM8750_REPO` to the repository in the source manifest at its pinned revision. Set `KERNEL_SOURCE`, `KERNEL_OUT` to the prepared ARM64 kernel build, `STOCK` to the original `ipam.ko`, `TEST_PYTHON` to Python with pyelftools, and `OUT` to a new directory. Use Android Clang r536225 and the prepared build tools on `PATH`.

~~~sh
bash tools/build_ipam_source_review.sh
~~~

The script extracts the pinned source into a private output directory, applies the recorded patch and builds twice. It does not load or install a module.

To repeat the isolated WDI comparisons and CRC/KCFI checks, set `REDWOOD_REPO` to the pinned Redwood checkout and use the same build variables with a new `OUT`.

~~~sh
bash tools/build_ipam_wdi_source_review.sh
~~~
