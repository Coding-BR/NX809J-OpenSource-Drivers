# zte_power_supply — ZTE U30 Air source reference

> **Histórico / Historical results** · [Resultado atual de 28/28 CRCs e testes ARM64 / Current CRC and ARM64 results](zte-power-supply-crc-result.md).

[English](#english) · [Português](#português) · [Fontes e inventário da pesquisa](zte-power-supply-research-sources.md)

## English

A public ZTE U30 Air kernel tree contains the same named power-supply subsystem. The reference is [the header](https://github.com/Enceka/android_kernel_zte_ums9620_mifi_u30air/blob/b50db5b6224c11db42a246e8fcdaad1e1d59f478/include/linux/zte_power_supply.h), [core](https://github.com/Enceka/android_kernel_zte_ums9620_mifi_u30air/blob/b50db5b6224c11db42a246e8fcdaad1e1d59f478/drivers/power/zte_supply/zte_power_supply_core.c) and [sysfs implementation](https://github.com/Enceka/android_kernel_zte_ums9620_mifi_u30air/blob/b50db5b6224c11db42a246e8fcdaad1e1d59f478/drivers/power/zte_supply/zte_power_supply_sysfs.c). The tree is a community-hosted copy of kernel 5.4.254. These files carry GPL-2.0-only notices. Unmodified copies and SHA-256 hashes are in [references](../references/zte-u30-air/source.json).

The [earlier U30-based variant](https://github.com/Coding-BR/NX809J-OpenSource-Drivers/tree/4428468/variants/u30-reference/zte_power_supply/) adapts the public type declarations to the local 6.12 build and retains the reconstructed implementation. The older source is a reference for the structures and behavior. It is not the exact NX809J source. The NX809J binary contains a compact table of 19 custom attribute names. Its visibility code compares property values to table indices. The draft uses the observed order, including `USB_SUSPEND` and `USB_PRESENT`, and the [attribute comparison](../validation/zte-power-supply-attribute-comparison.json) confirms all 19 names and positions.

The older header starts its custom enum after the standard property list. The draft uses indices starting at zero to match the NX809J table. This interpretation still requires confirmation against all consumer behavior. The layout assertions pass with thermal and LED triggers enabled, as reported by the device configuration.

The [earlier ABI audit](../validation/zte-power-supply-abi-u30.json) reported **8 of 28 matching CRCs**, 26 matching function KCFI prefixes and 66 matching imported versions. None of the six CRCs requested by the two live holders match. The name lookup was corrected to compare the descriptor name, as observed in the stock binary. Host tests and the arm64 diagnostic build passed. The build used diagnostic symbol versions and did not generate BTF. No device module was installed or loaded.

### Reproduce

Use revision `4428468` for the earlier result. The current branch has the thermal header and phandle corrections.

~~~sh
SOURCE_VARIANT=u30 tools/test_zte_power_supply_abi.sh
SOURCE_VARIANT=u30 tools/build_zte_power_supply_abi.sh
python3 tools/compare_zte_power_supply_attrs.py --stock "$STOCK" --candidate "$OUT/module/zte_power_supply.ko"
~~~

The build requires the variables and prepared kernel described in the [kABI investigation](zte-power-supply-kabi.md). The comparison requires pyelftools. The original variant remains available with `SOURCE_VARIANT=abi`.

## Português

Encontramos uma árvore pública do kernel do ZTE U30 Air com o mesmo subsistema. O [cabeçalho](https://github.com/Enceka/android_kernel_zte_ums9620_mifi_u30air/blob/b50db5b6224c11db42a246e8fcdaad1e1d59f478/include/linux/zte_power_supply.h), o [núcleo](https://github.com/Enceka/android_kernel_zte_ums9620_mifi_u30air/blob/b50db5b6224c11db42a246e8fcdaad1e1d59f478/drivers/power/zte_supply/zte_power_supply_core.c) e o [sysfs](https://github.com/Enceka/android_kernel_zte_ums9620_mifi_u30air/blob/b50db5b6224c11db42a246e8fcdaad1e1d59f478/drivers/power/zte_supply/zte_power_supply_sysfs.c) são da versão 5.4.254. Os arquivos originais e seus hashes estão em [references](../references/zte-u30-air/source.json), com os avisos GPL preservados.

A variante experimental adapta as declarações públicas e mantém a implementação reconstruída. A tabela do NX809J tem 19 nomes próprios da ZTE. O código de visibilidade compara os valores das propriedades com os índices da tabela. A variante reproduz os 19 nomes e a ordem observada, incluindo `USB_SUSPEND` e `USB_PRESENT`. A numeração foi inferida e ainda precisa de confirmação funcional.

A busca por nome foi corrigida para comparar o nome do descritor, conforme observado no binário original. A compilação e os testes locais passaram. Na revisão `4428468` havia **8 de 28 CRCs coincidentes**. Os seis CRCs usados pelos dois dependentes divergiam. O código do U30 Air é uma referência útil, sem comprovação de equivalência completa com o NX809J. Nenhum módulo foi instalado ou carregado no aparelho.
