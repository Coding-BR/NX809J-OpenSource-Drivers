# cdsprm · Reconstrução / Reconstruction

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](cdsprm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline.** O módulo gerencia solicitações de recursos do CDSP. Coincidiram 41/41 funções, 68/68 CRCs, 10/10 exportações e as seções e relocações normalizadas. A base pública precisou da interface `/proc/dcvs_clients` observada no binário NX809J. Quatro verificações simuladas de relatório passaram. A assinatura local Coding-BR PKCS#7 foi verificada.

O prefixo de release de `vermagic` difere. Os CRCs vieram da tabela diagnóstica. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes e patch](../references/nx809j-cdsprm/SOURCE.md) · [Código](../drivers/cdsprm/) · [Auditoria](../validation/cdsprm-candidate.json) · [Funções](../validation/cdsprm-function-comparison.json) · [Seções](../validation/cdsprm-runtime-comparison.json) · [Teste](../validation/cdsprm-host-test.txt) · [Certificado público](../certificates/coding-br-cdsprm.pem).

## English

**Offline match.** The module manages CDSP resource requests. 41/41 functions, 68/68 CRCs, 10/10 exports and normalized sections and relocations matched. The public base needed the `/proc/dcvs_clients` interface observed in the NX809J binary. Four simulated reporting checks passed. The local Coding-BR PKCS#7 signature was verified.

The `vermagic` release prefix differs. CRCs came from the diagnostic table. Kernel acceptance and physical behavior remain untested. The offline assessment predates the device trial.

[Sources and patch](../references/nx809j-cdsprm/SOURCE.md) · [Code](../drivers/cdsprm/) · [Audit](../validation/cdsprm-candidate.json) · [Functions](../validation/cdsprm-function-comparison.json) · [Sections](../validation/cdsprm-runtime-comparison.json) · [Test](../validation/cdsprm-host-test.txt) · [Public certificate](../certificates/coding-br-cdsprm.pem).
