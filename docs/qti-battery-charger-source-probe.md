# qti_battery_charger · sondagem de fonte / Source probe

## Português

O NX809J foi consultado somente para leitura em 02/01/2027. O módulo `qti_battery_charger` estava carregado e seu Build ID correspondia ao original arquivado. As fontes de alimentação battery, usb e wireless apontavam para esse módulo. Na coleta, a bateria informava Charging e Good, o USB estava online e o carregamento sem fio estava offline. Esses valores são uma observação do driver presente, sem ensaio da candidata.

A fonte OnePlus SM8850 fixada no [manifesto](../references/nx809j-oneplus-source-review/sources.json) foi compilada em duas árvores independentes como objeto ARM64. Os objetos de cada fonte foram idênticos nas duas compilações. Dos 127 nomes de funções do original, o objeto principal contém 58 nomes, dos quais 57 são comuns. Dez coincidiram em bytes e chamadas externas diretas. Vinte e três coincidiram após normalizar chamadas internas e conferir chamadas externas.

Uma sondagem separada de três funções específicas da ZTE coincidiu nos bytes e nas chamadas externas diretas. Uma quarta função, `zte_battery_psy_set_prop`, foi reconstruída provisoriamente a partir da análise do original. O objeto ARM64 é reproduzível, mas seus bytes ainda diferem. Cinco cenários com serviços simulados no computador passaram. As quatro funções ainda não estão integradas ao carregador. As demais funções, dados, layout, CRCs, KCFI e comportamento precisam de reconstrução e comparação. O resultado continua parcial. Nenhum `.ko` foi produzido nesta sondagem e nenhum módulo foi instalado.

## English

The NX809J was queried read-only on January 2, 2027. The loaded `qti_battery_charger` build ID matched the archived stock module. The battery, USB and wireless power supplies were bound to it. At capture time the battery reported Charging and Good, USB was online and wireless was offline. These observations describe the currently loaded driver.

The pinned OnePlus SM8850 source was compiled as an ARM64 object in two separate trees. Each source produced identical objects across builds. The main object has 58 named functions, 57 shared with the 127 stock names. Ten matched in raw bytes and direct external calls. Twenty-three matched after internal-call normalization and direct external-call comparison.

A separate probe matched three ZTE-specific functions in raw bytes and direct external calls. A fourth function, `zte_battery_psy_set_prop`, was provisionally reconstructed from stock analysis. Its ARM64 object is reproducible but its bytes still differ. Five host scenarios with mocked services passed. None of the four functions is integrated into the charger. Remaining functions, data, layout, CRCs, KCFI and behavior still require reconstruction and comparison. This is partial work. No `.ko` was produced or installed.

## Evidências e reprodução / Evidence and reproduction

- [Resultados de objetos](../validation/qti-battery-charger-source-probe/report.json) · [Funções ZTE provisórias](../drivers/qti_battery_charger_probe/zte_callbacks.c) · [Escrita provisória](../drivers/qti_battery_charger_probe/zte_battery_set_prop.c) · [Teste simulado](../tests/test_qti_battery_set_prop_probe.py)
- [Leitura do aparelho](../validation/battery-pmic-live-readonly.json) · [Configuração](../validation/battery-pmic-kernel-config-review.json)
- [Documentação Kbuild](https://docs.kernel.org/kbuild/modules.html)

A fonte OnePlus e seus cabeçalhos têm revisão, licença e SHA-256 no manifesto. As funções ZTE são uma reconstrução provisória a partir da análise do binário original de SHA-256 `d544cbeab03b0c2e2f447fad008e03229a8ccefa71612289e878e6a29a471d9d`. Os offsets observados ainda precisam ser associados a estruturas verificadas. / The source manifest records revision, license and hashes. The provisional ZTE functions were reconstructed from the identified stock binary. Observed offsets still need verified structure definitions.

~~~sh
export KERNEL_SOURCE KERNEL_OUT STOCK OUT TEST_PYTHON
bash tools/build_qti_battery_source_probe.sh
~~~

O script copia a árvore de saída do kernel e exige um caminho de saída novo, sem espaços ou parênteses. / The script copies the kernel output tree and requires a new output path without spaces or parentheses.

A coleta opcional a seguir só lê propriedades selecionadas por ADB / Optional collection reads selected properties over ADB only

~~~sh
python3 tools/collect_battery_pmic_readonly.py --adb "$ADB" --stock-dir "$STOCK_DIR"
~~~
