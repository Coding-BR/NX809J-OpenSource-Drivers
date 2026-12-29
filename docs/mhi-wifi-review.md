# MHI · revisão offline para Wi-Fi / offline Wi-Fi review

## Português

O MHI é uma camada de transporte compartilhada por dispositivos Qualcomm. A candidata pública de WCN6740 foi compilada como módulo genérico para comparar sua interface com o MHI original do NX809J. O transporte atende outros dispositivos além do Wi-Fi. A compilação ficou apenas no computador.

### Resultado

- O módulo original tem 134 CRCs de importação. Os 102 usados pela candidata coincidem com os CRCs correspondentes do original. A candidata não usa 32 importações do original.
- Das 63 exportações do original, 10 estão ausentes na candidata. Outras 53 têm CRC diferente. A candidata acrescenta uma exportação.
- Nome e licença coincidem. Dependências e `vermagic` diferem. A comparação de código, dados e relocações também falhou.
- A compilação usou uma tabela diagnóstica baseada nos módulos locais. O provedor PCI foi conferido por CRC. A propriedade de três símbolos IPC foi inferida dos metadados. A tabela não comprova a ABI do kernel.
- O perfil Google com `CONFIG_WCN_GOOGLE` falhou no vínculo por referências não exportadas a `dma_direct_alloc` e `dma_direct_free`. A compilação genérica omite esse define. A [sondagem somente leitura](../validation/wifi-stack-device-readonly-20261229.json) confirmou o build ID original ativo. Nenhum perfil foi carregado ou instalado.

O próximo passo é comparar as definições públicas e os layouts de estruturas com os consumidores originais de MHI e localizar as APIs ausentes, em especial as relacionadas a transferência e tempos. O módulo continua parcial e não é adequado para instalação.

### Fontes e reprodução

A fonte usada é [Google WCN6740 CNSS2, revisão fixa](https://android.googlesource.com/kernel/google-modules/wlan/qcom/wcn6740/cnss2/+/109f2e08965e042007386ca0492fb119acaf3790/mhi/). Os arquivos originais estão em [drivers/mhi/upstream](../drivers/mhi/upstream/). O [manifesto](../references/google-wcn6740-mhi/sources.json) registra URLs, revisões, licenças, hashes e uso de cada arquivo. O [registro de alternativas](../references/google-wcn6740-mhi/reviewed-alternatives.json) inclui os arquivos consultados do kernel Android e de árvores OnePlus e LineageOS. Esses arquivos não entraram na compilação.

O script adapta somente cópias temporárias para as assinaturas de callbacks e a API de números aleatórios do kernel preparado. O cabeçalho IPC vem da [fonte pública já registrada](../references/nx809j-mhi-dev-uci/SOURCE.md). O perfil habilita `CONFIG_MHI_BUS_MISC` e usa Clang Android r536225 com `KBUILD_GENDWARFKSYMS_STABLE=1`. O build local avisou que o compilador difere daquele usado no kernel preparado e não gerou BTF por falta de `vmlinux`.

Use um diretório novo para cada saída. `STOCK_MODULE_DIR` deve conter os módulos originais locais autorizados. `KERNEL_SOURCE`, `KERNEL_OUT` e `ANDROID_CLANG_BIN` devem apontar para a árvore preparada, sua saída e o diretório do compilador.

~~~sh
bash tools/prepare_mhi_wifi_symvers.sh "$STOCK_MODULE_DIR" "$SYMVERS_DIR"
python3 tools/build_mhi_wifi_review.py \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --clang-bin "$ANDROID_CLANG_BIN" --symvers "$SYMVERS_DIR/providers.symvers" \
  --output "$MHI_BUILD_DIR"
python3 tools/compare_module_versions.py --stock "$STOCK_MODULE_DIR/mhi.ko" \
  --candidate "$MHI_BUILD_DIR/module/mhi.ko"
~~~

[CRCs](../validation/mhi-wifi-review-versions.json) · [Metadados](../validation/mhi-wifi-review-metadata.json) · [Resumo de código e relocações](../validation/mhi-wifi-review-runtime-summary.json)

## English

The public WCN6740 MHI source built as a generic module for offline comparison. MHI is shared by Qualcomm devices. The candidate has 102 matching import CRCs, 32 fewer imports, 53 differing export CRCs, 10 missing exports and one additional export. Dependencies, vermagic, code, data and relocation comparisons differ.

The Google profile failed to link because of unexported DMA direct functions. The generic profile omits that define. The symbol table is diagnostic and three IPC owners were inferred. No module was loaded or installed. The next work is to compare public structures and original consumers and recover missing APIs. The source manifest and commands above document the inputs and adaptations.
