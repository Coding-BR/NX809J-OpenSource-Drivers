# heap_mem_ext_v01 · Reconstrução / Reconstruction

> **Atualização / Update** Boot e identidade aprovados no NX809J. / Boot and identity passed on NX809J. [Ensaio / Trial](heap-mem-ext-v01-device-trial.md). A comunicação QMI permanece sem teste físico. / Physical QMI communication remains untested.

## Português

**Correspondência offline de dados.** O módulo fornece descritores QMI de alocação, liberação e consulta de memória. O original não contém funções executáveis. Coincidiram as seções normalizadas, relocações, 7/7 exportações e 2/2 CRCs. Sete verificações de esquema passaram. A assinatura local Coding-BR PKCS#7 foi verificada.

O prefixo de release de `vermagic` difere. Os CRCs vieram da tabela diagnóstica. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. Nesta etapa offline, nada foi instalado ou carregado.

[Preparação do ensaio](heap-mem-ext-v01-image-preflight.md) · [Fontes](../references/nx809j-heap_mem_ext_v01/SOURCE.md) · [Código](../drivers/heap_mem_ext_v01/) · [Auditoria](../validation/heap_mem_ext_v01-candidate.json) · [Seções](../validation/heap_mem_ext_v01-runtime-comparison.json) · [Teste](../validation/heap_mem_ext_v01-host-test.txt) · [Certificado público](../certificates/coding-br-heap_mem_ext_v01.pem).

## English

**Offline data match.** The module provides QMI descriptors for memory allocation, freeing and size queries. The original has no executable functions. Normalized sections, relocations, 7/7 exports and 2/2 CRCs matched. Seven schema checks passed. The local Coding-BR PKCS#7 signature was verified.

The `vermagic` release prefix differs. CRCs came from the diagnostic table. Kernel acceptance and physical behavior remain untested. Nothing was installed or loaded during this offline stage.

[Trial preparation](heap-mem-ext-v01-image-preflight.md#english) · [Sources](../references/nx809j-heap_mem_ext_v01/SOURCE.md) · [Code](../drivers/heap_mem_ext_v01/) · [Audit](../validation/heap_mem_ext_v01-candidate.json) · [Sections](../validation/heap_mem_ext_v01-runtime-comparison.json) · [Test](../validation/heap_mem_ext_v01-host-test.txt) · [Public certificate](../certificates/coding-br-heap_mem_ext_v01.pem).
