# CoreSight TPDM · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](coresight-tpdm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada com revisão de ABI pendente.** O driver coincidiu em 50/50 símbolos de função, 41/41 CRCs de importação e nas seções e relocações verificadas. As dependências declaradas coincidem. Não há exportações. A assinatura PKCS#7 local Coding-BR foi verificada e passaram 8 verificações simuladas de callbacks.

A compilação habilita o CSR e o SCM e usa o cabeçalho CoreSight da revisão OnePlus. Os CRCs dos provedores CoreSight e CoreSight CSR foram conferidos nos binários coletados. A propriedade de `qcom_scm_get_sec_dump_state` foi inferida da dependência `qcom-scm`, cujo binário não estava disponível.

O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel, o rastreamento e o hardware seguem sem teste. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed with ABI review pending.** The driver matched 50/50 function symbols, 41/41 import CRCs and the checked sections and relocations. Declared dependencies match. There are no exports. The local Coding-BR PKCS#7 signature was verified and 8 simulated callback checks passed.

The build enables CSR and SCM and uses the OnePlus CoreSight header. CoreSight and CoreSight CSR provider CRCs were checked against the collected binaries. Ownership of `qcom_scm_get_sec_dump_state` was inferred from the `qcom-scm` dependency, whose binary was unavailable.

The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance, tracing and hardware remain untested. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-coresight-tpdm/SOURCE.md) · [Código / Code](../drivers/coresight-tpdm/) · [Auditoria / Audit](../validation/coresight-tpdm-candidate.json) · [Funções / Functions](../validation/coresight-tpdm-functions.json) · [Seções / Sections](../validation/coresight-tpdm-runtime.json) · [Certificado / Certificate](../certificates/coding-br-coresight-tpdm.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/coresight-tpdm.ko PROVIDERS=/path/stock-modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_coresight_tpdm.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-coresight-tpdm-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
