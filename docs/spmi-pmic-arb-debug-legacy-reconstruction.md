# spmi-pmic-arb-debug · Auditoria de integração / Integration audit

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](spmi-pmic-arb-debug-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

A comparação anterior foi preservada em [auditoria original](../validation/spmi-pmic-arb-debug-legacy-candidate.json). O artefato recebeu remoção de depuração e assinatura Coding-BR. A comparação estática conferiu bytes e chamadas das funções, seções e relocações normalizadas, CRCs, exportações e sufixo de vermagic. A assinatura CMS foi verificada. O teste estático não exercitou o hardware.

## English

The [original audit](../validation/spmi-pmic-arb-debug-legacy-candidate.json) is preserved. Debug information was removed and the artifact was signed with Coding-BR. Static checks covered function bytes and branches, normalized sections and relocations, CRCs, exports, the vermagic suffix and CMS signature. The static checks did not exercise hardware.

[Auditoria / Audit](../validation/spmi-pmic-arb-debug-candidate.json) · [Relocações / Relocations](../validation/spmi-pmic-arb-debug-legacy-runtime-comparison.json) · [Certificado / Certificate](../certificates/coding-br-nx809j-legacy.pem)
