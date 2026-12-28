# coresight-tmc-sec · Auditoria de integração / Integration audit

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](coresight-tmc-sec-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

A comparação anterior foi preservada em [auditoria original](../validation/coresight-tmc-sec-legacy-candidate.json). O artefato recebeu remoção de depuração e assinatura Coding-BR. A comparação estática conferiu bytes e chamadas das funções, seções e relocações normalizadas, CRCs, exportações e sufixo de vermagic. A assinatura CMS foi verificada. A identidade do original e os proprietários dos símbolos foram observados no kernel ativo. Os CRCs de importação coincidem com os do original. O teste estático não exercitou o hardware.

## English

The [original audit](../validation/coresight-tmc-sec-legacy-candidate.json) is preserved. Debug information was removed and the artifact was signed with Coding-BR. Static checks covered function bytes and branches, normalized sections and relocations, CRCs, exports, the vermagic suffix and CMS signature. The live kernel provided the original identity and symbol ownership. Import CRCs match the original. The static checks did not exercise hardware.

[Auditoria / Audit](../validation/coresight-tmc-sec-candidate.json) · [Relocações / Relocations](../validation/coresight-tmc-sec-legacy-runtime-comparison.json) · [Certificado / Certificate](../certificates/coding-br-nx809j-legacy.pem) · [Proprietários / Owners](../validation/coresight-tmc-sec-abi-owners.json)
