# hwmon · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](hwmon-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** O módulo fornece a classe sysfs de monitoramento de hardware. A base NX809J recebeu duas funções de gerenciamento de recursos do Android Common 6.6. O [patch](../drivers/hwmon/reconstruction.patch) registra a alteração.

A comparação reproduziu 65/65 CRCs, 47/47 funções e 11/11 exportações. As seções e relocações normalizadas coincidem. A compilação usou o caminho de origem do binário original para comparar os marcadores de alocação. O teste local verificou quatro casos de índice de atributos.

A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-hwmon/SOURCE.md) · [Código](../drivers/hwmon/) · [Auditoria](../validation/hwmon-candidate.json) · [Funções](../validation/hwmon-function-comparison.json) · [Seções](../validation/hwmon-runtime-comparison.json) · [Teste](../validation/hwmon-host-test.txt) · [Certificado](../certificates/coding-br-hwmon.pem).

## English

**Offline candidate.** The module provides the hardware monitoring sysfs class. Two resource management functions from Android Common 6.6 were added to the NX809J base. The [patch](../drivers/hwmon/reconstruction.patch) records the change.

Comparison reproduced 65/65 CRCs, 47/47 functions and 11/11 exports. Normalized sections and relocations match. The build used the original binary's source path for allocation tag comparison. Four local attribute index cases passed.

The Coding-BR PKCS#7 signature was verified locally. CRCs came from the diagnostic table. The vermagic release prefix differs. Kernel acceptance and physical behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-hwmon/SOURCE.md) · [Code](../drivers/hwmon/) · [Audit](../validation/hwmon-candidate.json) · [Functions](../validation/hwmon-function-comparison.json) · [Sections](../validation/hwmon-runtime-comparison.json) · [Test](../validation/hwmon-host-test.txt) · [Certificate](../certificates/coding-br-hwmon.pem).
