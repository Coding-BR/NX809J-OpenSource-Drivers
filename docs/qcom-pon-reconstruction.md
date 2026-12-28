# qcom-pon · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](qcom-pon-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** O driver Qualcomm de inicialização e modo de reinício apresentou 11/11 entradas de versão, 4/4 funções com bytes iguais e correspondência das seções e relocações selecionadas. Dez verificações simuladas cobrem falhas de inicialização, registro de modo, escrita de bits e propagação de erros.

A fonte Linux 6.12.23 recebeu apenas metadados Coding-BR. O CRC de `devm_reboot_mode_register` veio da exportação do módulo original `reboot-mode`. A assinatura PKCS#7 foi verificada localmente. O prefixo de release de vermagic difere. O kernel e o circuito de reinício permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/linux-qcom-pon/SOURCE.md) · [Código](../drivers/qcom_pon/) · [Auditoria](../validation/qcom-pon-candidate.json) · [Funções](../validation/qcom-pon-function-comparison.json) · [Seções](../validation/qcom-pon-runtime-comparison.json) · [Teste](../validation/qcom-pon-host-test.txt) · [Certificado](../certificates/coding-br-qcom-pon.pem).

## English

**Offline candidate.** The Qualcomm power-on and reboot-mode driver matched 11/11 version entries, 4/4 function byte sequences and selected sections and relocations. Ten simulated checks cover probe failures, mode registration, bit writes and error propagation.

Linux 6.12.23 source received Coding-BR metadata only. The `devm_reboot_mode_register` CRC came from the original `reboot-mode` module export. The PKCS#7 signature was verified locally. The vermagic release prefix differs. Kernel acceptance and reboot hardware remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/linux-qcom-pon/SOURCE.md) · [Code](../drivers/qcom_pon/) · [Audit](../validation/qcom-pon-candidate.json) · [Functions](../validation/qcom-pon-function-comparison.json) · [Sections](../validation/qcom-pon-runtime-comparison.json) · [Test](../validation/qcom-pon-host-test.txt) · [Certificate](../certificates/coding-br-qcom-pon.pem).

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
REBOOT_MODE_PROVIDER=/path/reboot-mode.ko STOCK=/path/qcom-pon.ko \
OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_qcom_pon_smd.sh qcom_pon
~~~
