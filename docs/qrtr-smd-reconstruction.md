# qrtr-smd · Reconstrução / Reconstruction

> **Revisão posterior / Later review** — [Ligação com fontes recompiladas / Source-linked build](qrtr-smd-source-link.md).

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qrtr-smd-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline com ABI pendente.** As seis funções coincidem byte a byte. As seções e relocações comparadas coincidem, assim como os 23 CRCs de importação da tabela diagnóstica. A assinatura PKCS#7 local foi verificada.

A fonte Qualcomm inclui a lista de serviços que não devem acordar o sistema e o tratamento de contexto de thread. A sondagem independente dos cabeçalhos reproduziu 2 de 5 CRCs de provedores. Os três CRCs de registro, remoção e postagem do endpoint QRTR divergem. A compilação dos provedores completos Crisp e LineageOS também reproduziu só 1/4 CRCs QRTR. O [relatório](../validation/qrtr-smd-full-provider-comparison.json) registra os valores. Precisamos confirmar a ABI do provedor antes de considerar o módulo apto para instalação. O prefixo de release de `vermagic` difere. Aceitação pelo kernel e funcionamento físico permanecem sem teste. O estado acima corresponde à etapa offline anterior ao ensaio.

[Fontes](../references/nx809j-qrtr-smd/SOURCE.md) · [Código](../drivers/qrtr_smd/) · [Auditoria](../validation/qrtr-smd-candidate.json) · [Funções](../validation/qrtr-smd-function-comparison.json) · [Seções](../validation/qrtr-smd-runtime-comparison.json) · [CRC dos provedores](../validation/qrtr-smd-abi-comparison.json) · [Certificado](../certificates/coding-br-qrtr-smd.pem).

## English

**Offline candidate with ABI review pending.** All six functions match byte for byte. The compared sections and relocations match, as do all 23 import CRCs from the diagnostic table. The local PKCS#7 signature was verified.

The Qualcomm source includes the no-wake service list and threaded context handling. The independent header probe reproduced 2 of 5 provider CRCs. The three QRTR endpoint registration, removal and posting CRCs differ. Full Crisp and LineageOS provider builds also matched only one of four QRTR CRCs. The [report](../validation/qrtr-smd-full-provider-comparison.json) records the values. The provider ABI needs confirmation before installation can be considered. The release prefix of `vermagic` differs. Kernel acceptance and physical behavior remain untested. The offline assessment predates the device trial.

[Sources](../references/nx809j-qrtr-smd/SOURCE.md) · [Code](../drivers/qrtr_smd/) · [Audit](../validation/qrtr-smd-candidate.json) · [Functions](../validation/qrtr-smd-function-comparison.json) · [Sections](../validation/qrtr-smd-runtime-comparison.json) · [Provider CRCs](../validation/qrtr-smd-abi-comparison.json) · [Certificate](../certificates/coding-br-qrtr-smd.pem).

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qrtr-smd.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_qrtr_smd.sh
~~~

Use Android Clang 12833971 and pyelftools. The probe is for offline CRC generation only.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-qrtr-smd-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
