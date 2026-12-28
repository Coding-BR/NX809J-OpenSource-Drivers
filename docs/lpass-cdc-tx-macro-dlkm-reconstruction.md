# lpass_cdc_tx_macro_dlkm · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](lpass_cdc_tx_macro_dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** A fonte NX809J reproduziu 73/73 CRCs, 36/36 funções e 0/0 exportações. As seções e relocações comparadas coincidem. O módulo controla parte do caminho de áudio LPASS TX.

Foram realizadas 8 verificações simuladas de análise de nomes de caminhos. A compilação habilitou Bolero 2.85 e os controladores SoundWire. A assinatura PKCS#7 Coding-BR foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento no aparelho permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-lpass-tx/SOURCE.md) · [Código](../drivers/lpass_cdc_tx_macro_dlkm/) · [Auditoria](../validation/lpass_cdc_tx_macro_dlkm-candidate.json) · [Funções](../validation/lpass_cdc_tx_macro_dlkm-function-comparison.json) · [Seções](../validation/lpass_cdc_tx_macro_dlkm-runtime-comparison.json) · [Teste](../validation/lpass_cdc_tx_macro_dlkm-host-test.txt) · [Certificado](../certificates/coding-br-lpass_cdc_tx_macro_dlkm.pem).

## English

**Offline candidate.** NX809J source reproduced 73/73 CRCs, 36/36 functions and 0 exports. Compared sections and relocations match. The module controls part of the LPASS TX audio path.

The host ran 8 simulated path name parsing checks. The build enabled Bolero 2.85 and SoundWire controllers. The local Coding-BR PKCS#7 signature was verified. CRCs came from the diagnostic table. The vermagic release prefix differs. Kernel acceptance and device behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-lpass-tx/SOURCE.md) · [Code](../drivers/lpass_cdc_tx_macro_dlkm/) · [Audit](../validation/lpass_cdc_tx_macro_dlkm-candidate.json) · [Functions](../validation/lpass_cdc_tx_macro_dlkm-function-comparison.json) · [Sections](../validation/lpass_cdc_tx_macro_dlkm-runtime-comparison.json) · [Test](../validation/lpass_cdc_tx_macro_dlkm-host-test.txt) · [Certificate](../certificates/coding-br-lpass_cdc_tx_macro_dlkm.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/lpass_cdc_tx_macro_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh lpass_cdc_tx_macro_dlkm
~~~
