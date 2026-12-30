# qsee_ipc_irq_bridge · Auditoria de integração / Integration audit

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qsee-ipc-irq-bridge-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

A comparação anterior foi preservada em [auditoria original](../validation/qsee-ipc-irq-bridge-legacy-candidate.json). O artefato recebeu remoção de depuração e assinatura Coding-BR. A comparação estática conferiu bytes e chamadas das funções, seções e relocações normalizadas, CRCs, exportações e sufixo de vermagic. A assinatura CMS foi verificada. A identidade do original e os proprietários dos símbolos foram observados no kernel ativo. Os CRCs de importação coincidem com os do original. O teste estático não exercitou o hardware.

## English

The [original audit](../validation/qsee-ipc-irq-bridge-legacy-candidate.json) is preserved. Debug information was removed and the artifact was signed with Coding-BR. Static checks covered function bytes and branches, normalized sections and relocations, CRCs, exports, the vermagic suffix and CMS signature. The live kernel provided the original identity and symbol ownership. Import CRCs match the original. The static checks did not exercise hardware.

[Auditoria / Audit](../validation/qsee-ipc-irq-bridge-candidate.json) · [Relocações / Relocations](../validation/qsee-ipc-irq-bridge-legacy-runtime-comparison.json) · [Certificado / Certificate](../certificates/coding-br-nx809j-legacy.pem) · [Proprietários / Owners](../validation/qsee-ipc-irq-bridge-abi-owners.json)

## Revisão adicional de fontes / Additional source review

Duas compilações limpas da [fonte OnePlus fixada](../references/nx809j-qsee-ipc-irq-bridge/strict-sources.json)
produziram o mesmo SHA-256. A comparação de execução normalizada passou.
A [auditoria](../validation/qsee-ipc-irq-bridge-source-crc-audit.json) encontrou
37/37 CRCs em fontes compiladas, sendo 32 do kernel, três da implementação IPC
e dois de um objeto remoteproc com configuração explícita. A integração dos
provedores completos e o hardware seguem sem validação nesta rodada.

Two clean builds produced the same SHA-256. Normalized runtime comparison
passed. The audit matched 37/37 imports to source-built CRCs. Full provider
integration and hardware remain unverified in this round. The new candidate
is unsigned and was not loaded.

[Runtime](../validation/qsee-ipc-irq-bridge-source-runtime.json) ·
[Versões / Versions](../validation/qsee-ipc-irq-bridge-source-versions.json) ·
[Resumo / Summary](../validation/qsee-ipc-irq-bridge-source-audit-candidate.json)

Use [build_qsee_ipc_source_review.sh](../tools/build_qsee_ipc_source_review.sh)
com `KERNEL_SOURCE`, `KERNEL_OUT`, `STOCK` e `OUT` definidos. Use uma pasta
de saída nova e o compilador Android preparado no PATH. / Set the variables
and use a new output directory with the prepared Android compiler on PATH.
