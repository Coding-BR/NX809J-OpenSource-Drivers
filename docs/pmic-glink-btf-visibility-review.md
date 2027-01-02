# PMIC GLINK · revisão de tipos e depuração / Type and debug review

## Português

A comparação usa o BTF do kernel coletado novamente do NX809J em 02/01/2027. Seu SHA-256 coincide com a coleta anterior. O ID de compilação do PMIC carregado coincide com o do módulo original arquivado. O aparelho não expôs BTF próprio para esse módulo.

A análise da cadeia de tipos de `pmic_glink_register_client` encontrou 232 tipos nomeados coincidentes. Em 47 tipos, o comparador encontrou diferenças de visibilidade das referências e o mesmo layout observado. Dois tipos privados não foram encontrados no BTF do dispositivo. Não houve casos ambíguos no comparador.

Três compilações da mesma fonte, com as opções de depuração padrão, `-fstandalone-debug` e `-fno-eliminate-unused-debug-types`, mantiveram 15/15 funções, runtime normalizado e três verificações KCFI coincidentes. Os CRCs de importação coincidiram. O CRC de registro continuou `0xe4412139` na fonte e `0xb0110b62` no original. Os outros dois CRCs de exportação coincidiram.

O BTF permite comparar os tipos observáveis. A versão de símbolo usa informações DWARF da unidade compilada. A análise não recuperou o grafo DWARF original nem explicou definitivamente o CRC. Não houve alteração de CRC por edição de metadados. Nenhum módulo foi instalado.

## English

The kernel BTF was read again from the NX809J on January 2, 2027. Its SHA-256 matches the earlier capture. The loaded PMIC build ID matches the archived stock module. Module-specific BTF was unavailable on the device.

The type closure of `pmic_glink_register_client` yielded 232 matching named types. The comparator classified 47 differences as reference visibility only, with matching observed layouts. Two private types were unobserved in device BTF. The comparator reported no ambiguous cases.

Three builds using default debug information, `-fstandalone-debug`, and `-fno-eliminate-unused-debug-types` retained 15/15 matching functions, normalized runtime and three matching KCFI checks. Import CRCs matched. The registration export remained `0xe4412139` in source versus `0xb0110b62` in stock. The other two export CRCs matched.

BTF supports comparison of observable types. Symbol versioning uses DWARF information from the compiled translation unit. The original DWARF graph and the definitive cause of the CRC difference remain unknown. No CRC metadata was patched. No module was installed.

## Evidências e reprodução / Evidence and reproduction

- [Comparação BTF](../validation/pmic-glink-btf-closure-review.json) · [Variantes de depuração](../validation/pmic-glink-debug-visibility-review.json)
- [Leitura do aparelho](../validation/battery-pmic-live-readonly.json) · [Configuração](../validation/battery-pmic-kernel-config-review.json)
- [Cadeia de fontes](rproc-pdr-ssr-source-chain-review.md) · [Versões DWARF no Linux](https://docs.kernel.org/kbuild/gendwarfksyms.html) · [Formato BTF](https://docs.kernel.org/bpf/btf.html)

Use a compilação PMIC e os provedores verificados da mesma sessão. O diretório de saída deve ser novo. / Use the verified same-session PMIC build and providers. Supply a new output directory.

~~~sh
export KERNEL_SOURCE KERNEL_OUT PMIC_BUILD STOCK OUT TEST_PYTHON
bash tools/build_pmic_debug_visibility_review.sh
~~~

Para comparar o BTF salvo com a compilação PMIC existente / To compare a saved BTF with the existing PMIC build

~~~sh
python3 tools/audit_pmic_glink_btf_closure.py \
  --module-build "$PMIC_BUILD" --device-btf "$DEVICE_BTF" \
  --gendwarfksyms "$GENDWARFKSYMS" --stock "$STOCK" --output "$NEW_OUTPUT"
~~~

O comparador requer `pahole`, `modprobe` e as dependências Python do projeto. Os hashes dos objetos podem variar com caminhos de compilação. Compare também os resultados de funções, runtime, KCFI e CRC. / Object hashes can vary with build paths. Compare function, runtime, KCFI and CRC results as well.

## Nomes dos parâmetros / Parameter names

Uma busca limitada examinou 680 pares de nomes de parâmetros na expansão de tipos emitida pelo compilador. O CRC da expansão original foi recalculado e conferido com o gerador. Nenhum par reproduziu o CRC do aparelho. A busca mantém os tipos e layouts da compilação local. A diferença pode estar em outra parte do grafo de tipos ou em opções de compilação ainda desconhecidas. A causa permanece aberta.

A bounded search tested 680 parameter-name pairs against the compiler-emitted type graph. The original graph CRC was calibrated against the generator. No pair matched the stock CRC. Types and layouts were held fixed. The cause remains unresolved.

[Resultado / Result](../validation/pmic-glink-register-parameter-names.json) · [Busca / Search](../tools/probe_pmic_glink_register_parameter_names.py)

```sh
python3 tools/probe_pmic_glink_register_parameter_names.py \
  --generator "$KERNEL_OUT/scripts/gendwarfksyms/gendwarfksyms" \
  --object "$PMIC_OBJECT" --stock "$STOCK" --output "$NEW_OUTPUT"
```

Use o objeto Kbuild não removido de símbolos da compilação PMIC. / Use the unstripped PMIC Kbuild object.
