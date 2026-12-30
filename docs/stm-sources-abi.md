# STM console, ftrace e heartbeat · Comparação offline / Offline comparison

## Português

As fontes Linux v6.12.23 de `stm_console`, `stm_ftrace` e `stm_heartbeat` coincidem com as fontes na árvore local NX809J. Cada candidata apresentou 5/5 funções coincidentes em bytes e chamadas externas diretas. As seções normalizadas e as dependências coincidiram.

| Módulo | CRCs do kernel | CRCs de `stm_core` |
| --- | ---: | ---: |
| `stm_console` | 3/3 | 3/3 |
| `stm_ftrace` | 6/6 | 3/3 |
| `stm_heartbeat` | 8/8 | 3/3 |

Os CRCs do kernel foram gerados das fontes locais. Os CRCs de `stm_core` vieram de fontes compiladas cujas nove exportações coincidiram com o original. A implementação completa desse provedor continua parcialmente validada. As três candidatas permanecem sem assinatura e sem instalação.

## English

Linux v6.12.23 sources for `stm_console`, `stm_ftrace` and `stm_heartbeat` match the local NX809J tree. Each candidate matched all five functions in raw bytes and direct external calls. Normalized sections and dependencies matched.

The kernel CRCs were generated from local source objects. The `stm_core` CRCs came from compiled sources whose nine exports matched the original. The provider implementation remains partially validated. All three candidates remain unsigned and uninstalled.

## Evidências / Evidence

- [Console](../validation/stm-console-source-abi-candidate.json) · [Código / Code](../drivers/stm_console_source/)
- [Ftrace](../validation/stm-ftrace-source-abi-candidate.json) · [Código / Code](../drivers/stm_ftrace_source/)
- [Heartbeat](../validation/stm-heartbeat-source-abi-candidate.json) · [Código / Code](../drivers/stm_heartbeat_source/)
- [Provedor / Provider](../references/nx809j-boot-candidates/stm_core.json) · [Fontes / Sources](../references/nx809j-stm-core/SOURCE.md)

## Reprodução / Reproduction

~~~sh
for module in stm_console stm_ftrace stm_heartbeat; do
  reference="nx809j-${module//_/-}-source-abi"
  python3 tools/build_source_diagnostic.py --module "$module" --reference "$reference" \
    --kernel-source /path/kernel_platform/common --kernel-out /path/prepared-kernel-output \
    --stock "/path/full_vendor_boot/$module.ko" --provider-directory /path/full_vendor_boot \
    --boot-manifest /path/FULL_VENDOR_BOOT_MANIFEST.json --test-python /path/venv/bin/python3 \
    --output "/path/new-output-$module"
done
~~~
