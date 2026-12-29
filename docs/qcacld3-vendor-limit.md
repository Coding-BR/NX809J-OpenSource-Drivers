# QCACLD3 · limite dos comandos de configuração

O original anuncia o atributo máximo 132 nos comandos de leitura e escrita de configuração Wi-Fi. A candidata anterior anunciava 137. A tabela tem 125 entradas de 56 bytes. Os únicos bytes diferentes na comparação bruta estavam nos dois campos de limite.

O [ajuste experimental](../references/nx809j-qcacld3/vendor-config-limit.patch) usa o valor do enumerador `QCA_WLAN_VENDOR_ATTR_CONFIG_EHT_EMLSR_LINKS`, definido como 132 na fonte selecionada. O objeto recompilado isoladamente coincidiu com os 7.000 bytes da tabela e os 221 destinos de relocação. A política de atributos coincide nos primeiros 2.128 bytes e tem 80 bytes adicionais na candidata.

O ajuste também foi incorporado a uma compilação completa isolada. O módulo resultante passou nas dez comparações de tabelas selecionadas. A comparação de funções encontrou 17.096 nomes coincidentes com referências suportadas e 2.124 diferentes ou sem resolução. O SHA-256 do módulo é `3c11e32a2ed770710889168d360bf5bfbf8594bccc30ca4294d2763cf5e4967f`.

Os handlers e seus limites de parsing continuam exigindo revisão. Os atributos adicionais podem ter outros consumidores. Não houve instalação ou teste do candidato no telefone.

A [classificação das instruções](../validation/qcacld3-instruction-classes.json) separou 745 funções com diferenças apenas em imediatos MOV, 293 com outras diferenças de instrução e 551 com tamanho diferente. Há ainda nomes repetidos e exclusivos. O comparador zera campos de relocação e não verifica os destinos nessa classificação. Os imediatos exigem análise individual para determinar se representam números de linha ou valores funcionais.

[Auditoria](../validation/qcacld3-vendor-limit-object.json) · [Comparador](../tools/audit_qcacld_vendor_limit.py) · [Recompilação isolada](../tools/build_qcacld_vendor_limit_object.py)

[Comparação do módulo completo](../validation/qcacld3-vendor-limit-full.json) · [Compilação completa](../tools/build_qcacld_vendor_limit_full.sh)

[Classificador de instruções](../tools/classify_qcacld_differences.py)

O executor reproduz a compilação de um objeto usando o comando Kbuild da candidata anterior. Os caminhos do kernel e da saída Kbuild registrados nesse comando precisam estar disponíveis. Use uma pasta de saída nova. O comando Kbuild deve vir da compilação local confiável.

~~~sh
python3 tools/build_qcacld_vendor_limit_object.py \
  --source "$HDD_SOURCE" --command-file "$HDD_COMMAND" \
  --kernel-out "$KERNEL_OUT" --clang-bin "$CLANG_BIN" --output "$NEW_OUTPUT"
python3 tools/audit_qcacld_vendor_limit.py --stock "$STOCK_QCA_KO" \
  --candidate "$NEW_OUTPUT/wlan_hdd_cfg80211.o"
~~~

Para repetir a compilação completa, use a árvore preparada e verificada da [revisão QCACLD3](qcacld3-review.md). Ela deve conter o perfil QMI OnePlus e os includes preparados.

~~~sh
bash tools/build_qcacld_vendor_limit_full.sh "$PREPARED_SOURCE" "$KERNEL_SOURCE" \
  "$KERNEL_OUT" "$CLANG_BIN" "$SYMVERS" "$NEW_OUTPUT" 12
~~~

O próximo trabalho técnico é verificar os handlers com atributos acima de 132 e comparar os caminhos de execução restantes. O teste de hardware depende de autorização específica e recuperação preparada.
