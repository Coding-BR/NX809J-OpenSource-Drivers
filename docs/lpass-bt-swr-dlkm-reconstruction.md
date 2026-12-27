# lpass_bt_swr_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Candidato offline.** O módulo gerencia votos de relógio e energia do caminho Bluetooth. A comparação reproduziu 48/48 CRCs, 13/13 funções e 0/0 exportações. As seções e relocações normalizadas coincidem.

Teste no computador: `PASS: 6 simulated LPASS Bluetooth vote checks`. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. Nada foi instalado ou carregado.

[Fontes](../references/nx809j-lpass-bt-swr/SOURCE.md) · [Código](../drivers/lpass_bt_swr_dlkm/) · [Auditoria](../validation/lpass_bt_swr_dlkm-candidate.json) · [Funções](../validation/lpass_bt_swr_dlkm-function-comparison.json) · [Seções](../validation/lpass_bt_swr_dlkm-runtime-comparison.json) · [Teste](../validation/lpass_bt_swr_dlkm-host-test.txt) · [Certificado](../certificates/coding-br-lpass_bt_swr_dlkm.pem).

## English

**Offline candidate.** The module manages clock and power votes for the Bluetooth path. Comparison reproduced 48/48 CRCs, 13/13 functions and 0/0 exports. Normalized sections and relocations match.

Host test: `PASS: 6 simulated LPASS Bluetooth vote checks`. The Coding-BR PKCS#7 signature was verified locally. CRCs came from the diagnostic table. The vermagic release prefix differs. Kernel acceptance and physical behavior remain untested. Nothing was installed or loaded.

[Sources](../references/nx809j-lpass-bt-swr/SOURCE.md) · [Code](../drivers/lpass_bt_swr_dlkm/) · [Audit](../validation/lpass_bt_swr_dlkm-candidate.json) · [Functions](../validation/lpass_bt_swr_dlkm-function-comparison.json) · [Sections](../validation/lpass_bt_swr_dlkm-runtime-comparison.json) · [Test](../validation/lpass_bt_swr_dlkm-host-test.txt) · [Certificate](../certificates/coding-br-lpass_bt_swr_dlkm.pem).
