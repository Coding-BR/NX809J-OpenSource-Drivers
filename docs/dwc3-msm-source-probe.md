# DWC3 MSM · reconstrução parcial / partial reconstruction

## Português

O DWC3 MSM integra o controlador USB 3 do Qualcomm ao gerenciamento de energia, papéis USB e componentes associados. A base pública [OnePlus SM8850](../references/nx809j-dwc3-msm-source-probe/sources.json) e a alternativa LineageOS foram compiladas como objetos ARM64. As revisões, URLs, licenças e hashes estão no registro de fontes. Os cabeçalhos internos do kernel fornecido estão em [kernel-headers.json](../references/nx809j-dwc3-msm-source-probe/kernel-headers.json).

A base OnePlus compartilha 128 dos 129 nomes de funções do original. A comparação encontrou 58 corpos brutos com destinos de chamadas externas coincidentes e 62 após normalizar chamadas internas. A alternativa LineageOS apresentou 46 e 48, respectivamente, com duas diferenças KCFI nos 89 nomes comparáveis. [Resultados OnePlus](../validation/dwc3-msm-source-probe/oneplus/report.json) · [Resultados LineageOS](../validation/dwc3-msm-source-probe/lineage/report.json).

A [adaptação experimental](../references/nx809j-dwc3-msm-source-probe/nx809j-online-control.patch) acrescenta o controle `set_usb_online`, registro do dispositivo e eventos de estado inferidos do módulo original. A análise estática observou conversão de inteiro, atualização de estado e notificação. A adaptação inclui destruição da classe na limpeza, que introduz a importação adicional `class_destroy`. A integração do estado nas demais transições ainda precisa de revisão.

O [objeto adaptado](../validation/dwc3-msm-source-probe/zte-online/report.json) contém os 129 nomes de funções do original. Foram 57 correspondências brutas e 62 normalizadas com chamadas externas coincidentes, além de 90 prefixos KCFI compartilhados sem diferenças. Os 209 nomes de importação do original aparecem no objeto, junto de `class_destroy`. A igualdade de nomes e prefixos não comprova equivalência funcional.

A compilação produziu um objeto relocável. A geração de um módulo com CRCs de importação e exportação verificados, a análise dos provedores e os testes funcionais seguem pendentes. Nenhum módulo foi carregado ou instalado. O estado de execução do smartphone permanece inalterado.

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

Only relocatable objects were built. Module CRCs, provider compatibility, runtime equivalence and hardware behavior remain unverified. No device changes occurred. The reproduction command above also accepts `oneplus` and `lineage`.
