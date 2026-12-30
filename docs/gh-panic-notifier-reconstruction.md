# gh_panic_notifier · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](gh-panic-notifier-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada, com revisão de ABI pendente.** O módulo distribui notificações de falha entre ambientes Gunyah. As 15 funções, 58 CRCs de importação, exportações, dependências e seções e relocações normalizadas coincidem com o original. Três verificações de nomes de recuperação passaram no computador. A assinatura PKCS#7 local Coding-BR foi verificada.

A propriedade de símbolos de provedores indisponíveis foi inferida pelos metadados do original e pelas fontes públicas. Os provedores Gunyah e de firmware ainda exigem comparação direta. O prefixo de versão em vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e o funcionamento com hardware e firmware seguem sem teste. Nada foi instalado ou gravado no aparelho.

## English

**Offline comparison passed, with ABI review pending.** The module distributes failure notifications across Gunyah environments. All 15 functions, 58 import CRCs, exports, dependencies, and normalized sections and relocations match the original. Selected host checks passed. The local Coding-BR PKCS#7 signature was verified.

Ownership of symbols from unavailable providers was inferred from original metadata and public sources. Gunyah and firmware providers still require direct comparison. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and hardware and firmware operation remain untested. Nothing was installed or written to the device.

[Fontes / Sources](../references/nx809j-gh-panic-notifier/SOURCE.md) · [Código / Code](../drivers/gh_panic_notifier/) · [Auditoria / Audit](../validation/gh-panic-notifier-candidate.json) · [Funções / Functions](../validation/gh-panic-notifier-function-comparison.json) · [Seções / Sections](../validation/gh-panic-notifier-runtime-comparison.json) · [Certificado / Certificate](../certificates/coding-br-gh-panic-notifier.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/gh_panic_notifier.ko PROVIDERS=/path/stock/modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_gunyah_candidate.sh gh_panic_notifier
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, Python com pyelftools e compilador C local. O script gera um candidato sem assinatura.

Requires Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools, and a host C compiler. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-gh-panic-notifier-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.

## Revisão estrita offline / Strict offline review

Coincidiram 15/15 funções, 44 CRCs do kernel, 14 CRCs de módulos e 2 exportações. Dependências e seções normalizadas também coincidiram. Sem assinatura ou instalação nesta revisão. / No signing or installation in this revision.

[Relatório](../validation/gh-panic-notifier-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-gh-panic-notifier-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/gh-panic-notifier/)
