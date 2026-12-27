# zte_power_supply — device CRC collection

> **Histórico / Historical results** · [Resultado atual de 28/28 CRCs e testes ARM64 / Current CRC and ARM64 results](zte-power-supply-crc-result.md).

[English](#english) · [Português](#português)

## English

Read-only collection from the NX809J userdebug device recovered all **28 exported CRC values** from the module ELF stored on the device. The [collection report](../validation/zte-power-supply-device-crcs.json) records the values, module hashes and build IDs.

The loaded modules' sysfs build IDs matched the collected files for `zte_power_supply`, `qti_battery_charger` and `zte_charger_policy`. All 28 CRC symbol names were present in the live kernel symbol list. The two consumers' files requested six CRCs in total, all matching the original. The stable kABI draft matches 8 of 28. The earlier default-mode draft matched 5. See the [kABI investigation](zte-power-supply-kabi.md).

The kernel has `CONFIG_PROC_KCORE` disabled and no module BTF files were exposed for these three modules. CRC values came from the device's on-disk ELF. Live symbol names and build IDs corroborate identity. The values were not read directly from kernel memory. No module was loaded or unloaded and no device files were changed.

Run the [collection tool](../tools/capture_zte_power_supply_crcs.py) with a new local output directory. It requires ADB with existing root access, readelf and kmod. The output includes copies of the three device modules. Keep them local.

~~~sh
tools/capture_zte_power_supply_crcs.py --adb "$ADB" --out "$NEW_LOCAL_DIRECTORY" --candidate "$DRAFT_KO"
~~~

The later [device recheck](../validation/zte-power-supply-device-recheck.json) compares the updated candidate against a fresh collection. The collected CRCs are useful for comparison. They do not establish compatible layouts or justify forcing CRCs.

## Português

A coleta somente de leitura recuperou **28 CRCs exportados** dos arquivos ELF no NX809J userdebug. O [relatório](../validation/zte-power-supply-device-crcs.json) registra os valores, hashes e identificadores de compilação.

Os identificadores dos três módulos carregados coincidiram com os arquivos coletados. Os 28 nomes de símbolos CRC apareceram na lista do kernel em execução. Os dois dependentes solicitam seis CRCs, todos iguais aos do original. A variante com kABI estável coincide em 8 dos 28. A versão anterior coincidia em 5. Veja a [investigação kABI](zte-power-supply-kabi.md).

O kernel está sem `CONFIG_PROC_KCORE` e não expôs arquivos BTF desses módulos. Os valores foram extraídos dos arquivos no aparelho. Os nomes e identificadores em execução corroboram a identidade dos módulos. Não foi possível ler os valores diretamente da memória do kernel. Nenhum módulo foi carregado ou removido e nenhum arquivo do aparelho foi alterado.

O comando acima gera uma nova pasta local com os módulos coletados e o relatório. A [nova coleta](../validation/zte-power-supply-device-recheck.json) inclui a comparação com o candidato atualizado.
