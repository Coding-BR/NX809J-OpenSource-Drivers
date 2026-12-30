# UFS Qualcomm · revisão de fontes / source review

## Português

O módulo original `ufs-qcom` controla o host UFS Qualcomm. A fonte pública LineageOS SM8850 foi compilada para ARM64 como objeto, com a rotina de afinidade e cinco funções da OnePlus SM8850. Os arquivos originais das fontes permanecem intactos em [referências](../references/nx809j-ufs-qcom-source-review/sources.json). O [registro da adaptação](../references/nx809j-ufs-qcom-source-review/adaptations.json) identifica as funções copiadas e a revisão de origem.

A comparação encontrou os 174 nomes de função do original no objeto. São 104 funções com bytes e chamadas externas diretas coincidentes, e 112 com chamadas internas normalizadas e chamadas externas diretas coincidentes. A rotina `ufs_qcom_toggle_pri_affinity` coincidiu em bytes e chamadas externas diretas. As contagens incluem funções geradas pelo compilador.

As opções de IPC logging, minidump, WALT e crypto QTI foram habilitadas para reproduzir interfaces observadas no original. São hipóteses de compilação. Ainda há funções divergentes e importações diferentes. O objeto não foi ligado como módulo, os CRCs não foram validados e o hardware não foi testado. O índice permanece parcial.

O próximo passo é revisar as funções divergentes e as importações, confirmar as opções e os tipos com fontes do kernel e só então validar a ligação e os CRCs. A cadeia de armazenamento exige testes específicos antes de qualquer declaração de equivalência.

## English

The Qualcomm UFS host source was compiled as an ARM64 object using the public LineageOS SM8850 tree and the OnePlus SM8850 affinity routine. The [source manifest](../references/nx809j-ufs-qcom-source-review/sources.json) pins URLs, revisions, licenses and hashes. The [adaptation record](../references/nx809j-ufs-qcom-source-review/adaptations.json) identifies the extracted functions.

All 174 stock function names appear in the object. Bytes and direct external branches match for 104 functions. With internal function branches normalized by name, 112 functions match. The affinity routine matches in bytes and direct external branches. Counts include compiler-generated functions.

IPC logging, minidump, WALT and QTI crypto were enabled as build assumptions based on stock interfaces. Functions and imports still differ. No module was linked, no CRCs were validated and no hardware test was performed. The index remains partial.

Next, review the differing functions and imports, confirm configuration and types against kernel sources, then validate linking and CRCs. Storage integration needs specific testing before claiming equivalence.

## Evidências / Evidence

[Resumo](../validation/ufs-qcom-source-review-candidate.json) · [Funções](../validation/ufs-qcom-source-review-functions.json)

## Reproduzir / Reproduce

Use uma árvore ARM64 preparada, Clang Android r536225 e Python com pyelftools. A pasta de saída deve ser nova e sem espaços ou parênteses. / Use a prepared ARM64 tree, Android Clang r536225 and Python with pyelftools. The output directory must be new and contain no spaces or parentheses.

~~~sh
"$TEST_PYTHON" tools/review_ufs_qcom_source.py \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock "$VENDOR_BOOT/ufs-qcom.ko" \
  --output /tmp/ufs-qcom-source-review \
  --report /tmp/ufs-qcom-review.json \
  --functions-report /tmp/ufs-qcom-functions.json
~~~

O hash do objeto pode variar com os caminhos de compilação e dados de depuração. Compare as métricas por função e os hashes das fontes. / Object hashes can vary with build paths and debug information. Compare function metrics and source hashes.
