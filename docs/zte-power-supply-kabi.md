# zte_power_supply — kABI versioning investigation

> **Histórico / Historical results** · [Resultado atual de 28/28 CRCs e testes ARM64 / Current CRC and ARM64 results](zte-power-supply-crc-result.md).

[English](#english) · [Português](#português)

## English

**The isolated draft matches 8 of 28 exported CRCs with stable kABI versioning. It remains incompatible.** The original module is active on the NX809J.

The same local object was checked with and without `gendwarfksyms --stable`. The ordinary calculation matched 5 CRCs and the stable calculation matched 8. The three additional matches were `zte_power_supply_class`, `zte_power_supply_find_ocv2cap_table` and `zte_power_supply_batinfo_ocv2cap`. The stable build was then compiled through Kbuild and independently checked with kmod.

The remaining 20 CRCs differ. All six imports used by the live holders still differ. The 26 function KCFI prefixes and 66 imported symbol versions match the reference. These checks do not establish structure layout or runtime equivalence.

Seven local experiments moved different combinations of the property enum, descriptor and state structure from C files into headers. They produced no additional matching CRCs. The expanded type strings changed, so the exact public declarations still matter. The original source headers have not been recovered.

The device CRCs were collected from the device's ELF files. All 28 live CRC symbol names were present, and the three loaded build IDs matched the collected files. The kernel does not expose `/proc/kcore`; live CRC values were not read directly from memory. See the [collection report](../validation/zte-power-supply-device-crcs.json).

### Evidence and reproduction

- [Stable build audit](../validation/zte-power-supply-abi-stable.json)
- [Versioning comparison](../validation/zte-power-supply-symversion-comparison.json)
- [Isolated source](../variants/abi/zte_power_supply/)
- [Build script](../tools/build_zte_power_supply_abi.sh)

The build script now enables `KBUILD_GENDWARFKSYMS_STABLE=1` by default. Set `STABLE=0` for the earlier calculation. The prepared kernel output and diagnostic symbol versions are still required as described in the [initial audit](zte-power-supply-abi.md). The build used Android NDK r28c Clang 19. Base `Module.symvers` was missing and BTF was not generated.

To compare both calculations on a built object, use the [comparison tool](../tools/compare_zte_power_supply_symversions.py).

~~~sh
tools/compare_zte_power_supply_symversions.py --object "$OBJECT" --gendwarfksyms "$GENDWARFKSYMS" --stock-report validation/zte-power-supply-device-crcs.json
~~~

No CRC was forced. No module was installed or loaded. The next work is to recover the exact vendor type definitions and identify which expanded type strings differ. A matching CRC alone cannot validate charging behavior.

## Português

**A variante isolada coincide em 8 de 28 CRCs com o versionamento kABI estável. Ela continua incompatível.** O módulo original permanece ativo no NX809J.

O mesmo objeto local foi comparado com e sem `gendwarfksyms --stable`. O cálculo comum coincidiu em 5 CRCs e o estável em 8. As três novas coincidências são `zte_power_supply_class`, `zte_power_supply_find_ocv2cap_table` e `zte_power_supply_batinfo_ocv2cap`. A compilação estável foi refeita pelo Kbuild e conferida com kmod.

Os 20 CRCs restantes divergem. Os seis símbolos usados pelos dois dependentes ainda divergem. Os 26 prefixos KCFI de funções e as 66 versões dos símbolos importados coincidem. Essas verificações não comprovam o layout completo nem o comportamento em execução.

Sete experimentos locais moveram combinações do enum, descritor e estrutura de estado para arquivos de cabeçalho. Nenhum aumentou a quantidade de CRCs coincidentes. As representações dos tipos expandidos mudaram. Os cabeçalhos originais do fornecedor ainda não foram recuperados.

Os CRCs do aparelho vieram dos arquivos ELF. Os nomes dos 28 símbolos apareceram no kernel ativo e os identificadores dos três módulos carregados coincidiram com os arquivos coletados. A leitura direta da memória permanece indisponível. Nenhum módulo foi instalado ou carregado.

O script de compilação usa agora o modo estável por padrão. Para reproduzir o cálculo anterior, defina `STABLE=0`. O próximo passo é recuperar as declarações exatas do fornecedor e comparar os tipos expandidos. Nenhum CRC foi imposto à variante.
