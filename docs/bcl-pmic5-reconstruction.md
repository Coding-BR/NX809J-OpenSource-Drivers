# bcl_pmic5 · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](bcl-pmic5-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada, com ABI e hardware pendentes.** O módulo monitora limites de corrente e tensão da bateria pelo PMIC. A nova compilação coincidiu em 20/20 funções brutas, 39/39 CRCs de importação, metadados e comparação normalizada de seções e relocações. Três builds limpos produziram o mesmo SHA-256. A assinatura local anterior está registrada separadamente.

Passaram 3.136 cenários ARM64 comparativos com regmap, interrupções, notificações, logs e travas simulados. Os casos cobrem tendência, habilitação de IRQ, leitura de tensão, configuração de limites, gravação de limites e tratamento de IRQ. A simulação de IRQ não inclui sensores aninhados de corrente ou tensão. A sondagem de layouts conferiu os offsets usados.

A base OnePlus foi adaptada para retirar recursos específicos do fabricante. O auxiliar térmico teve a chamada `set_trips` removida na mudança de modo conforme as instruções do módulo original. Esse comportamento exige revisão antes de testes físicos. O tratamento de falhas de habilitação de wake IRQ reproduz o original e ainda precisa de avaliação de segurança.

A propriedade dos símbolos IPC foi observada em leitura no aparelho. O binário do provedor e seus CRCs em execução permanecem sem comparação direta. O BTF não foi gerado por falta de vmlinux. O candidato atual está sem assinatura e não foi instalado. Aceitação pelo kernel, sondagem, concorrência e funcionamento do PMIC permanecem sem teste. Nada foi gravado no aparelho.

## English

**Offline comparison passed, with ABI and hardware pending.** The module monitors battery current and voltage limits through the PMIC. The new build matched 20/20 raw functions, 39/39 import CRCs, metadata and normalized sections and relocations. Three clean builds produced the same SHA-256. The earlier local signature is recorded separately.

3,136 comparative ARM64 scenarios passed with mocked regmap, interrupts, notifications, logging and locks. Cases cover trend, IRQ enablement, voltage readings, threshold configuration and writes, and IRQ handling. IRQ simulation excludes nested current and voltage sensors. Layout probes checked the offsets used.

The OnePlus base was adapted to remove vendor-specific features. The thermal helper's `set_trips` call during mode changes was removed to match the original module's instructions. This behavior needs review before physical testing. Wake IRQ failure handling follows the original and still needs a safety assessment.

IPC symbol ownership was observed in a read-only device snapshot. The provider binary and live CRCs remain unavailable for direct comparison. BTF was not generated because vmlinux was unavailable. The current candidate is unsigned and was not installed. Kernel acceptance, probe, concurrency and physical PMIC operation remain untested. Nothing was written to the device.

[Fontes / Sources](../references/nx809j-bcl-pmic5/SOURCE.md) · [Código / Code](../drivers/bcl_pmic5/) · [Revisão / Review](../validation/bcl-pmic5-offline-review.json) · [Funções / Functions](../validation/bcl-pmic5-offline-functions.json) · [CRCs](../validation/bcl-pmic5-offline-versions.json) · [Emulação / Emulation](../validation/bcl-pmic5-offline-arm64.json) · [Registro anterior / Earlier record](../validation/bcl-pmic5-candidate.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/bcl_pmic5.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_bcl_pmic5.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, Python com pyelftools e Unicorn e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 kernel build files, pyelftools, Unicorn and a host C compiler. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-bcl-pmic5-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.

## Revisão estrita offline / Strict offline review

A comparação com provedores recompilados passou em 20/20 funções brutas, 37 CRCs do kernel, 2 CRCs de módulos e 0 exportações. As seções e relocações normalizadas e as dependências coincidiram. Esta candidata não foi assinada ou instalada nesta revisão. A operação física permanece sem teste nesta revisão. Os ensaios anteriores permanecem como histórico.

The comparison with rebuilt providers matched raw functions, kernel and module CRCs, exports, normalized sections and relocations, and dependencies. This revision was unsigned and uninstalled. Physical behavior remains untested for this revision. Earlier trials remain historical.

[Relatório / Report](../validation/bcl-pmic5-strict-upgrade-candidate.json) · [Fontes / Sources](../references/nx809j-bcl-pmic5-source-abi/evidence.json) · [Comparações / Comparisons](../validation/strict-provider-upgrades/bcl-pmic5/)
