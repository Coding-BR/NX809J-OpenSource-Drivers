# DWC3 MSM · reconstrução parcial / partial reconstruction

## Português

O DWC3 MSM integra o controlador USB 3 do Qualcomm ao gerenciamento de energia, papéis USB e componentes associados. A base pública [OnePlus SM8850](../references/nx809j-dwc3-msm-source-probe/sources.json) e a alternativa LineageOS foram compiladas como objetos ARM64. As revisões, URLs, licenças e hashes estão no registro de fontes. Os cabeçalhos internos do kernel fornecido estão em [kernel-headers.json](../references/nx809j-dwc3-msm-source-probe/kernel-headers.json).

A base OnePlus compartilha 128 dos 129 nomes de funções do original. A comparação encontrou 58 corpos brutos com destinos de chamadas externas coincidentes e 62 após normalizar chamadas internas. A alternativa LineageOS apresentou 46 e 48, respectivamente, com duas diferenças KCFI nos 89 nomes comparáveis. [Resultados OnePlus](../validation/dwc3-msm-source-probe/oneplus/report.json) · [Resultados LineageOS](../validation/dwc3-msm-source-probe/lineage/report.json).

A [adaptação experimental](../references/nx809j-dwc3-msm-source-probe/nx809j-online-control.patch) acrescenta o controle `set_usb_online`, registro do dispositivo e eventos de estado inferidos do módulo original. A análise estática observou conversão de inteiro, atualização de estado e notificação. A adaptação inclui destruição da classe na limpeza, que introduz a importação adicional `class_destroy`. A integração do estado nas demais transições ainda precisa de revisão.

O [objeto adaptado](../validation/dwc3-msm-source-probe/zte-online/report.json) contém os 129 nomes de funções do original. Foram 57 correspondências brutas e 62 normalizadas com chamadas externas coincidentes, além de 90 prefixos KCFI compartilhados sem diferenças. Os 209 nomes de importação do original aparecem no objeto, junto de `class_destroy`. A igualdade de nomes e prefixos não comprova equivalência funcional.

Esta etapa exploratória produziu um objeto relocável. A etapa seguinte, descrita abaixo, gerou o módulo parcial e verificou seus CRCs e provedores. Os testes funcionais seguem pendentes. Nenhum módulo foi carregado ou instalado. O estado de execução do smartphone permanece inalterado.

### Reproduzir

Com a árvore do kernel e a saída preparada indicadas em [build-inputs.json](../references/nx809j-dwc3-msm-source-probe/build-inputs.json), Android Clang 12833971 no PATH, Python de testes com pyelftools e o original verificado, use uma pasta de saída nova.

```bash
"$TEST_PYTHON" tools/probe_dwc3_msm_source.py \
  --variant zte-online --kernel-source "$KERNEL_SOURCE" \
  --kernel-out "$KERNEL_OUT" --stock "$STOCK_DIR/dwc3-msm.ko" \
  --test-python "$TEST_PYTHON" --output "$NEW_OUTPUT"
```

As opções `oneplus` e `lineage` reproduzem as bases sem adaptação. O script verifica hashes, copia a saída do kernel para a pasta de trabalho e gera comparações de funções e KCFI. O hash do objeto pode variar com o caminho de compilação.

## English

The Qualcomm DWC3 MSM USB glue driver was compiled offline from pinned OnePlus and LineageOS sources. OnePlus shared 128 of 129 stock function names, with 58 raw and 62 normalized matches when external call targets also matched. LineageOS yielded 46 and 48, with two differences among 89 shared KCFI tags.

The experimental NX809J online-control patch adds the inferred sysfs control and state events. Its object shares all 129 stock function names, with 57 raw and 62 normalized matches under the same criteria. All 90 shared KCFI tags match. All 209 stock undefined names are present, with one additional `class_destroy` import for cleanup. State integration across all role transitions remains under review.

This exploratory stage built relocatable objects. The subsequent section records the partial module and CRC checks. Runtime equivalence and hardware behavior remain unverified. No device changes occurred. The reproduction command above also accepts `oneplus` and `lineage`.

## Módulo parcial compilado / Partial module build

A etapa seguinte produziu um `dwc3_msm.ko` ARM64 offline. A [fonte derivada](../variants/abi-rebuilt/dwc3_msm/dwc3-msm-core.c), a [proveniência](../references/nx809j-dwc3-msm-source-partial/provenance.json) e a [configuração](../references/nx809j-dwc3-msm-source-partial/diagnostic.json) identificam a variante. Os CRCs foram gerados da fonte de 195 símbolos do kernel e de 15 importações de provedores recompilados. O relatório inclui 210 CRCs originais coincidentes, contando `module_layout`, e a importação adicional `class_destroy`. Os 10 CRCs de exportação e os 10 prefixos KCFI exportados coincidem.

O provedor [WCD USBSS](wcd-usbss-i2c-source-diagnostic.md) permanece parcial. Os demais provedores diretos passaram na comparação offline de fonte. A comparação de funções manteve 57/129 corpos brutos e 62/129 após normalização das chamadas internas, verificando destinos externos. O runtime completo diverge. A segunda compilação do módulo produziu o mesmo SHA-256 usando os mesmos provedores em cache validado. Não houve instalação, carregamento ou teste físico.

[Relatório](../validation/dwc3-msm-source-partial-candidate.json) · [Versões](../validation/dwc3-msm-source-partial/versions.json) · [Funções](../validation/dwc3-msm-source-partial/functions.json) · [Runtime](../validation/dwc3-msm-source-partial/runtime.json) · [KCFI](../validation/dwc3-msm-source-partial/kcfi.json) · [Repetição](../validation/dwc3-msm-source-partial/reproducibility.json) · [Busca de provedores](../validation/dwc3-msm-abi-leads.json).

The offline ARM64 module build generated 195 kernel CRCs and 15 imports from rebuilt providers. All 210 stock CRCs, including `module_layout`, match. `class_destroy` is an additional import. All 10 export CRCs and exported KCFI tags match. WCD USBSS remains partial. Raw and normalized function comparisons remain 57/129 and 62/129. Full runtime differs. A repeat root build using the validated provider cache produced the same SHA-256. No module was installed or loaded.

### Reproduzir / Reproduce

Use Android Clang 12833971, the prepared kernel output and the pinned stock modules. The output directory must be new. Provider compilation needs several GiB of free space.

~~~sh
python3 tools/build_source_diagnostic.py --module dwc3_msm \
  --reference nx809j-dwc3-msm-source-partial --kernel-source /path/kernel-source \
  --kernel-out /path/prepared-kernel-out --stock /path/originals/dwc3-msm.ko \
  --provider-directory /path/originals --test-python /path/venv/bin/python3 \
  --provider-cache /path/new-provider-cache --output /path/new-output
~~~

A comparação estática e a repetição não estabelecem equivalência funcional. / Static comparison and repeatability do not establish functional equivalence.
