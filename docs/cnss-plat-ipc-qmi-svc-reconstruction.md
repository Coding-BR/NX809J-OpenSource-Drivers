# cnss_plat_ipc_qmi_svc · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](cnss_plat_ipc_qmi_svc-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** A fonte pública SM8650 reproduziu 36/36 CRCs de versão, 15/15 exportações e 16/16 funções com bytes iguais. As seções selecionadas coincidem após a normalização documentada. O teste local cobre a criação e liberação do contexto de arquivos QMI.

A fonte SM8750 foi testada primeiro e divergiu em 12 das 17 funções comparadas. Foi selecionada a versão SM8650. O cabeçalho IPC histórico e a configuração de logging estão registrados nas fontes.

A assinatura PKCS#7 foi verificada localmente. Os CRCs vieram da tabela diagnóstica. O prefixo de release de vermagic difere. A aceitação pelo kernel e o comportamento físico permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/lineage-sm8650-cnss-ipc/SOURCE.md) · [Código](../drivers/cnss_plat_ipc_qmi_svc/) · [Auditoria](../validation/cnss_plat_ipc_qmi_svc-candidate.json) · [Funções](../validation/cnss_plat_ipc_qmi_svc-function-comparison.json) · [Seções](../validation/cnss_plat_ipc_qmi_svc-runtime-comparison.json) · [Teste](../validation/cnss_plat_ipc_qmi_svc-host-test.txt) · [Certificado](../certificates/coding-br-cnss_plat_ipc_qmi_svc.pem).

## English

**Offline candidate.** Public SM8650 source reproduced 36/36 version CRCs, 15/15 exports and 16/16 matching function byte sequences. Selected sections match after documented normalization. The local test covers QMI file-context creation and release.

SM8750 source was tested first and differed in 12 of 17 compared functions. SM8650 was selected. The historical IPC header and logging configuration are recorded with the sources.

The local PKCS#7 signature was verified. CRCs came from the diagnostic symbol table. The vermagic release prefix differs. Kernel acceptance and physical behavior remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/lineage-sm8650-cnss-ipc/SOURCE.md) · [Code](../drivers/cnss_plat_ipc_qmi_svc/) · [Audit](../validation/cnss_plat_ipc_qmi_svc-candidate.json) · [Functions](../validation/cnss_plat_ipc_qmi_svc-function-comparison.json) · [Sections](../validation/cnss_plat_ipc_qmi_svc-runtime-comparison.json) · [Test](../validation/cnss_plat_ipc_qmi_svc-host-test.txt) · [Certificate](../certificates/coding-br-cnss_plat_ipc_qmi_svc.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/cnss_plat_ipc_qmi_svc.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_vendor_offline.sh cnss_plat_ipc_qmi_svc
~~~
