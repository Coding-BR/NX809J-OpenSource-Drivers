# Haptic AW86938 · pesquisa de fonte / source probe

## Português

A base pública AWINIC da revisão [atomx-sm8350](https://github.com/atomx-sm8350/android_driver_awinic_vibrator/tree/1ed2f4e518aa38809c95918ab9223505177729ee/hv_haptics) contém suporte ao identificador AW86938. Os quatro arquivos usados estão em [fontes](../references/nx809j-haptic-86938-source-probe/sources.json), com URL, revisão e hashes. A cópia local converte apenas finais de linha CRLF para LF.

A compilação exploratória adaptou a inclusão de pinctrl e a assinatura de `aw_i2c_probe` à API I²C do kernel 6.12. Foi gerado um objeto ARM64 com a família AW8693X habilitada. A comparação encontrou 5 funções brutas coincidentes entre 160 funções do original e 153 do objeto candidato. O objeto ainda apresenta diferenças nas importações. Não foi produzido um módulo com CRCs validados.

O original contém recursos adicionais, incluindo funções Richtap. A fonte exploratória precisa de revisão substancial. Uma [segunda fonte SM8850](../references/nx809j-haptic-86938-source-probe/alternative-sources.json) foi examinada. A tentativa de compilar essa base sem adaptações adicionais parou em referências e tipos específicos do fornecedor. As duas bases permanecem pistas de pesquisa.

Nenhum módulo foi instalado ou carregado. O [relatório](../validation/haptic-86938-source-probe/report.json) e as [comparações](../validation/haptic-86938-source-probe/functions.json) registram o alcance da tentativa.

### Reproduzir

Com o compilador Android build 12833971 no PATH, as fontes e a saída preparada do kernel, o módulo original verificado e o Python de testes disponíveis, use uma pasta de saída nova.

```bash
"$TEST_PYTHON" tools/probe_haptic_86938_source.py \
  --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
  --stock "$STOCK_DIR/haptic_86938.ko" --test-python "$TEST_PYTHON" \
  --output "$NEW_OUTPUT"
```

O script copia a saída do kernel para a pasta de trabalho e compila apenas o objeto de diagnóstico.

## English

The pinned public AWINIC source supports the AW86938 chip. The probe adapted a pinctrl include and the I²C probe signature to kernel 6.12, then built an ARM64 object. Five raw function bodies matched among 160 stock functions and 153 candidate functions. Import names still differ. No module with verified CRCs was produced.

The stock module contains additional features, including Richtap functions. A second SM8850 source was examined. Its unadapted build encountered vendor-specific references and type differences. Both sources remain research leads. No device installation or loading occurred. The linked report and command record the scope of the probe.
