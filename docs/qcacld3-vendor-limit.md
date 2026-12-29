# QCACLD3 · limite dos comandos de configuração

O original anuncia o atributo máximo 132 nos comandos de leitura e escrita de configuração Wi-Fi. A candidata anterior anunciava 137. A tabela tem 125 entradas de 56 bytes. Os únicos bytes diferentes na comparação bruta estavam nos dois campos de limite.

O [ajuste experimental](../references/nx809j-qcacld3/vendor-config-limit.patch) usa o valor do enumerador `QCA_WLAN_VENDOR_ATTR_CONFIG_EHT_EMLSR_LINKS`, definido como 132 na fonte selecionada. O objeto recompilado isoladamente coincidiu com os 7.000 bytes da tabela e os 221 destinos de relocação. A política de atributos coincide nos primeiros 2.128 bytes e tem 80 bytes adicionais na candidata.

O ajuste ainda não foi incorporado a uma compilação completa do módulo. Os handlers e seus limites de parsing continuam exigindo revisão. Os atributos adicionais podem ter outros consumidores. Não houve instalação ou teste no telefone.

[Auditoria](../validation/qcacld3-vendor-limit-object.json) · [Comparador](../tools/audit_qcacld_vendor_limit.py) · [Recompilação isolada](../tools/build_qcacld_vendor_limit_object.py)

O executor reproduz a compilação de um objeto usando o comando Kbuild da candidata anterior. Os caminhos do kernel e da saída Kbuild registrados nesse comando precisam estar disponíveis. Use uma pasta de saída nova. O comando Kbuild deve vir da compilação local confiável.

~~~sh
python3 tools/build_qcacld_vendor_limit_object.py \
  --source "$HDD_SOURCE" --command-file "$HDD_COMMAND" \
  --kernel-out "$KERNEL_OUT" --clang-bin "$CLANG_BIN" --output "$NEW_OUTPUT"
python3 tools/audit_qcacld_vendor_limit.py --stock "$STOCK_QCA_KO" \
  --candidate "$NEW_OUTPUT/wlan_hdd_cfg80211.o"
~~~

Próximo trabalho técnico é verificar os handlers com atributos acima de 132, comparar a política completa e recompilar o módulo em uma árvore isolada. O teste de hardware depende de autorização específica e recuperação preparada.
