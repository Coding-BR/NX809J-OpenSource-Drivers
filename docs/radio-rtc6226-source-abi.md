# radio-i2c-rtc6226-qca · validação offline / offline validation

## Português

O módulo de rádio FM RTC6226 passou na comparação estrita offline. Os 53 corpos de função coincidiram em bytes, assim como as seções normalizadas, dependências e 78 CRCs de importação gerados da fonte do kernel. O módulo não exporta símbolos.

Os dois arquivos C e o cabeçalho foram copiados sem alterações da árvore pública SM8850 na revisão `efee6f411184886b0fbdaf63fc9db36b3ed96036`. A [proveniência](../references/nx809j-radio-i2c-rtc6226-qca-strict-sources/sources.json) registra URLs, licenças e hashes. O [Kbuild local](../drivers/radio-i2c-rtc6226-qca/Makefile) usa a ordem dos componentes observada no ELF original. A ordem inicial inversa preservava os corpos das funções e alterava a disposição das seções.

[Relatório](../validation/radio-i2c-rtc6226-qca-strict-upgrade-candidate.json) · [Fontes e provedores](../references/nx809j-radio-i2c-rtc6226-qca-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/radio-i2c-rtc6226-qca/)

A candidata foi posteriormente assinada e preparada para ensaio local. Foi instalada e teve boot e registro confirmados. Consulte o [ensaio](radio-rtc6226-trial.md). A operação do sintonizador e a recepção permanecem sem validação física.

## English

The RTC6226 FM radio module passed strict offline comparison. All 53 function bodies matched in raw bytes, along with normalized sections, dependencies and all 78 import CRCs generated from kernel source. The module has no exports.

The two C files and header are unchanged from the pinned public SM8850 tree. The [source record](../references/nx809j-radio-i2c-rtc6226-qca-strict-sources/sources.json) lists URLs, licenses and hashes. The local Kbuild uses the component order observed in the stock ELF. The initial reverse order preserved function bodies but changed section layout.

The candidate was subsequently signed and prepared locally. It was installed and boot and registration were confirmed. See the [trial](radio-rtc6226-trial.md). Physical tuner operation and reception remain unverified.
