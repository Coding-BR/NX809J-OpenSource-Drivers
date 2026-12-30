# dmesg_dumper · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](dmesg-dumper-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada, com revisão de ABI pendente.** O módulo coleta registros de falha entre máquinas virtuais e ajusta os horários dos registros. As 18 funções, 63 CRCs de importação, exportações, dependências e seções e relocações normalizadas coincidem com o original. Cinco verificações de horário passaram no computador. A assinatura PKCS#7 local Coding-BR foi verificada.

A propriedade de símbolos de provedores indisponíveis foi inferida pelos metadados do original e pelas fontes públicas. Os provedores Gunyah e de firmware ainda exigem comparação direta. O prefixo de versão em vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e o funcionamento com hardware e firmware seguem sem teste. Nada foi instalado ou gravado no aparelho.

## English

**Offline comparison passed, with ABI review pending.** The module collects failure logs across virtual machines and adjusts log timestamps. All 18 functions, 63 import CRCs, exports, dependencies, and normalized sections and relocations match the original. Selected host checks passed. The local Coding-BR PKCS#7 signature was verified.

Ownership of symbols from unavailable providers was inferred from original metadata and public sources. Gunyah and firmware providers still require direct comparison. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and hardware and firmware operation remain untested. Nothing was installed or written to the device.

[Fontes / Sources](../references/nx809j-dmesg-dumper/SOURCE.md) · [Código / Code](../drivers/dmesg_dumper/) · [Auditoria / Audit](../validation/dmesg-dumper-candidate.json) · [Funções / Functions](../validation/dmesg-dumper-function-comparison.json) · [Seções / Sections](../validation/dmesg-dumper-runtime-comparison.json) · [Certificado / Certificate](../certificates/coding-br-dmesg-dumper.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/dmesg_dumper.ko PROVIDERS=/path/stock/modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_gunyah_candidate.sh dmesg_dumper
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, Python com pyelftools e compilador C local. O script gera um candidato sem assinatura.

Requires Android Clang 19 r536225, ARM64 kernel build files, Python with pyelftools, and a host C compiler. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-dmesg-dumper-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.

## Revisão estrita offline / Strict offline review

Coincidiram 18/18 funções, 48 CRCs do kernel, 15 CRCs de módulos e 0 exportações. Dependências e seções normalizadas também coincidiram. Sem assinatura ou instalação nesta revisão. / No signing or installation in this revision.

[Relatório](../validation/dmesg-dumper-strict-upgrade-candidate.json) · [Fontes](../references/nx809j-dmesg-dumper-source-abi/evidence.json) · [Comparações](../validation/strict-provider-upgrades/dmesg-dumper/)
