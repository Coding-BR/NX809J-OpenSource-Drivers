# LED pattern trigger · Reconstrução offline / Offline reconstruction

## Português

O código Linux v6.12.23 do `ledtrig-pattern` coincide byte a byte com a fonte na árvore local NX809J. A candidata usa a fonte pública preservada em [linux-ledtrig-pattern](../references/linux-ledtrig-pattern/SOURCE.md), sem os metadados adicionados à candidata histórica.

As 17/17 funções coincidiram em bytes e chamadas externas diretas. Os 28/28 CRCs importados foram gerados de objetos das fontes do kernel local. As seções e relocações normalizadas e as dependências coincidiram. O módulo não exporta símbolos.

A candidata permanece sem assinatura e não foi instalada ou testada no aparelho. O histórico de dispositivo no índice refere-se a testes anteriores.

## English

The Linux v6.12.23 `ledtrig-pattern` source matches the local NX809J kernel source byte for byte. The candidate uses the public source preserved in [linux-ledtrig-pattern](../references/linux-ledtrig-pattern/SOURCE.md), without the metadata added to the historical candidate.

All 17 functions matched in raw bytes and direct external calls. All 28 import CRCs were generated from local kernel source objects. Normalized sections, relocations and dependencies matched. The module exports no symbols.

The candidate remains unsigned and uninstalled. The device history in the index refers to earlier tests.

[Relatório / Report](../validation/ledtrig-pattern-source-abi-candidate.json) · [Funções / Functions](../validation/source-abi/ledtrig-pattern/functions.json) · [Runtime](../validation/source-abi/ledtrig-pattern/runtime.json) · [Código / Code](../drivers/ledtrig_pattern_source/)

## Reprodução / Reproduction

~~~sh
python3 tools/build_source_diagnostic.py --module ledtrig-pattern \
  --reference nx809j-ledtrig-pattern-source-abi \
  --kernel-source /path/kernel_platform/common --kernel-out /path/prepared-kernel-output \
  --stock /path/full_vendor_boot/ledtrig-pattern.ko --test-python /path/venv/bin/python3 \
  --output /path/new-output
~~~
