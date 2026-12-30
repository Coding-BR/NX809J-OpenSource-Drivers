# rproc_qcom_common · Revisão SSR offline / Offline SSR review

## Português

A [variante SSR](../variants/nx809j-stock-review/rproc_qcom_common/qcom_common.c) altera a ordem de dois inicializadores designados em três callbacks. Os valores dos campos permanecem iguais. Com Clang Android 19 r536225, a mudança reproduziu a disposição das instruções do módulo original.

A comparação encontrou 48/48 funções com bytes brutos idênticos e runtime normalizado coincidente. Os 82 CRCs de importação, 22 de exportação e 18 prefixos KCFI de funções exportadas coincidem. Duas compilações em diretórios novos produziram o mesmo SHA-256. Dez cenários SSR emulados passaram com temporizadores e notificadores simulados.

A origem dos CRCs ainda limita a conclusão. São 74 de objetos do kernel e oito de provedores GLINK, GLINK SMEM, SMD e SMEM compilados de fonte. O GLINK principal mantém a correção de limites e permanece parcial. A integração completa, a comunicação com firmware e o hardware permanecem sem teste. A variante não foi assinada nem instalada.

## English

The [SSR variant](../variants/nx809j-stock-review/rproc_qcom_common/qcom_common.c) changes the order of two designated initializers in three callbacks. Field values remain unchanged. With Android Clang 19 r536225, this reproduced the stock instruction layout.

The comparison found 48/48 identical raw function bodies and matching normalized runtime. All 82 import CRCs, 22 export CRCs and 18 exported-function KCFI prefixes match. Two fresh builds produced the same SHA-256. Ten emulated SSR scenarios passed with mocked timers and notifiers.

CRC provenance limits the conclusion. There are 74 from kernel objects and eight from source-built GLINK, GLINK SMEM, SMD and SMEM providers. The main GLINK retains its bounds correction and remains partial. Full integration, firmware communication and hardware remain untested. The variant was neither signed nor installed.

## Evidências / Evidence

[Alteração / Change](../references/nx809j-rproc-qcom-common-ssr-order/ssr-initializer-order.patch) · [Origem / Source record](../references/nx809j-rproc-qcom-common-ssr-order/sources.json) · [Relatório / Report](../validation/rproc-qcom-common-ssr-order-candidate.json) · [Funções / Functions](../validation/rproc-ssr-order-functions.json) · [Runtime](../validation/rproc-ssr-order-runtime.json) · [CRCs](../validation/rproc-ssr-order-source-crcs.json) · [Emulação / Emulation](../validation/rproc-ssr-order-emulation.json) · [Reprodutibilidade / Reproducibility](../validation/rproc-ssr-order-reproducibility.json)

## Reproduzir / Reproduce

~~~sh
python3 tools/build_rproc_ssr_order_review.py \
  --kernel-source /path/kernel --kernel-out /path/prepared-writable-build \
  --stock-dir /path/original-modules --built-smd /path/source-built/qcom_smd.ko \
  --built-smem /path/source-built/smem.ko --built-glink /path/source-built/qcom_glink.ko \
  --built-glink-smem /path/source-built/qcom_glink_smem.ko --test-python /path/venv/bin/python \
  --output /path/new-output
~~~

O script atualiza arquivos gerados em `--kernel-out`. Os provedores compilados devem corresponder aos hashes dos relatórios indicados no script. O relatório do GLINK principal registra a diferença funcional preservada. Requer Clang Android 19 r536225, pyelftools e Unicorn. / The script updates generated files in `--kernel-out`. Built providers must match the report hashes referenced by the script. The main GLINK report records the retained behavior difference. Requires Android Clang 19 r536225, pyelftools and Unicorn.
