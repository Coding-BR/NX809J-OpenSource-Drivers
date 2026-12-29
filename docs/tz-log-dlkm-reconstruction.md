# tz_log_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](tz-log-dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline com revisão do provedor pendente.** O módulo expõe registros de diagnóstico do ambiente de execução confiável. As 19/19 funções coincidem em bytes, assim como os 51/51 CRCs de importação. As seções e relocações comparadas coincidem. Passaram oito verificações simuladas de delimitadores do log. A assinatura PKCS#7 Coding-BR foi verificada.

Os sete CRCs SCM foram reproduzidos por uma sondagem de tipos compilada localmente. Os nomes dos parâmetros fazem parte do cálculo desses CRCs. O CRC de `tmelog_process_request` também coincide com a exportação do `tmecom-intf_dlkm` original. As dependências coincidem com o original após atribuição dos símbolos na tabela de compilação. A propriedade SCM foi inferida a partir das dependências originais. O binário do provedor `qcom-scm` ainda precisa ser conferido diretamente.

O prefixo de release de `vermagic` difere. A compilação usou a tabela diagnóstica e não gerou BTF por falta de `vmlinux`. Aceitação pelo kernel, chamadas ao ambiente confiável e leitura de logs reais permanecem sem teste. Nenhuma instalação ou gravação no aparelho foi feita.

[Fontes](../references/nx809j-tz-log/SOURCE.md) · [Código](../drivers/tz_log_dlkm/) · [Auditoria](../validation/tz-log-dlkm-candidate.json) · [CRC SCM e TME](../validation/tz-log-dlkm-scm-abi.json) · [Funções](../validation/tz-log-dlkm-function-comparison.json) · [Seções](../validation/tz-log-dlkm-runtime-comparison.json) · [Certificado](../certificates/coding-br-tz-log-dlkm.pem)

## English

**Offline match with provider review pending.** The module exposes trusted execution environment diagnostic logs. All 19 functions match in bytes, as do all 51 import CRCs. Compared sections and relocations match. Eight simulated log delimiter checks passed. The local Coding-BR PKCS#7 signature was verified.

A locally compiled type probe reproduced the seven SCM CRCs. Parameter names contribute to these CRCs. The `tmelog_process_request` CRC also matches the original `tmecom-intf_dlkm` export. Dependencies match stock after symbol ownership was assigned in the build table. SCM ownership was inferred from stock dependencies. The `qcom-scm` provider binary still needs direct verification.

The `vermagic` release prefix differs. The build used the diagnostic symbol table and skipped BTF because `vmlinux` was unavailable. Device kernel acceptance, trusted-environment calls and real log reading remain untested. No installation or device write was performed.

[Sources](../references/nx809j-tz-log/SOURCE.md) · [Code](../drivers/tz_log_dlkm/) · [Audit](../validation/tz-log-dlkm-candidate.json) · [SCM and TME CRCs](../validation/tz-log-dlkm-scm-abi.json) · [Functions](../validation/tz-log-dlkm-function-comparison.json) · [Sections](../validation/tz-log-dlkm-runtime-comparison.json) · [Certificate](../certificates/coding-br-tz-log-dlkm.pem)

## Reproduzir / Reproduce

~~~sh
export KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers
STOCK=/path/tz_log_dlkm.ko TMECOM_PROVIDER=/path/tmecom-intf_dlkm.ko \
OUT=/path/new-build TEST_PYTHON=/path/venv/bin/python bash tools/build_tz_log_dlkm.sh
OUT=/path/new-probe bash tools/build_tz_log_scm_probe.sh
~~~

Use Android Clang 19 r536225, an ARM64 kernel build tree and Python with pyelftools. The probe produces type-only exports for CRC comparison. Never load the probe. The private signing key is excluded from the repository.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-tz-log-dlkm-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
