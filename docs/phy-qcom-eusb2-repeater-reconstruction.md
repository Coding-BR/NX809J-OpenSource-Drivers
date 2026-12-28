# phy-qcom-eusb2-repeater · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](phy-qcom-eusb2-repeater-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** Repetidor eUSB2 da PMIC Qualcomm. 21/21 entradas de versão e 7/7 funções com bytes idênticos. A seção .rodata tem ordem diferente, mas os sete objetos nomeados e as relocações selecionadas coincidem. Dez verificações simuladas cobrem reguladores, ajustes, modos e timeout.

[Fontes](../references/linux-phy-qcom-eusb2-repeater/SOURCE.md) · [Código](../drivers/phy_qcom_eusb2_repeater/) · [Auditoria](../validation/phy-qcom-eusb2-repeater-candidate.json) · [Teste local](../validation/phy-qcom-eusb2-repeater-host-test.txt) · [Seções](../validation/phy-qcom-eusb2-repeater-runtime-comparison.json) · [Funções](../validation/phy-qcom-eusb2-repeater-function-comparison.json).

Versão `coding-br-phy-qcom-eusb2-repeater-1` · Build ID `9bda98c3ef1673ecaa296a3f4ecd29f5a3ae92e2` · SHA-256 assinado `86f190cd65c6b3d81273fb2dac716ad7eb35ae9574d6b731714301f3f83a1711`.

A assinatura PKCS#7 foi verificada com o [certificado público Coding-BR](../certificates/coding-br-phy-qcom-eusb2-repeater.pem). Os CRCs de importação vieram da tabela diagnóstica de módulos originais. O prefixo de release de vermagic difere, enquanto os demais campos coincidem. A regra [same_magic](https://github.com/gregkh/linux/blob/v6.12.23/kernel/module/version.c) ignora o prefixo quando há CRCs. A aceitação real pelo kernel e o funcionamento no aparelho permanecem pendentes. Nenhum módulo foi instalado nesta rodada.

Para reproduzir o build, prepare a [toolchain](../references/android-clang-r536225/SOURCE.md), o kernel e a tabela diagnóstica correspondentes. Execute com diretório de saída novo

~~~sh
KERNEL_SOURCE=/caminho/kernel KERNEL_OUT=/caminho/build \
SYMVERS=/caminho/simbolos-diagnosticos.symvers STOCK=/caminho/phy-qcom-eusb2-repeater.ko \
OUT=/caminho/saida-nova TEST_PYTHON=/caminho/venv/bin/python \
bash tools/build_phy_qcom_eusb2_repeater.sh
~~~

O Python de teste requer pyelftools. A assinatura exige uma chave privada local e o `scripts/sign-file` do kernel. As chaves privadas não são publicadas. Os hashes do build podem variar com os caminhos e a configuração.

## English

**Offline candidate.** Qualcomm PMIC eUSB2 repeater. 21/21 version entries and 7/7 function byte sequences match. The .rodata order differs, while its seven named objects and selected relocations match. Ten simulated checks cover regulators, tuning, modes and timeout.

[Source](../references/linux-phy-qcom-eusb2-repeater/SOURCE.md) · [Code](../drivers/phy_qcom_eusb2_repeater/) · [Audit](../validation/phy-qcom-eusb2-repeater-candidate.json) · [Teste local](../validation/phy-qcom-eusb2-repeater-host-test.txt) · [Sections](../validation/phy-qcom-eusb2-repeater-runtime-comparison.json) · [Functions](../validation/phy-qcom-eusb2-repeater-function-comparison.json).

The public Coding-BR certificate verified the local PKCS#7 signature. Import CRCs came from the existing diagnostic table of original modules. The release prefix in vermagic differs while the remaining fields match. Kernel acceptance and physical behavior remain untested. No module was installed in this round. The build command above requires the matching toolchain, kernel configuration and diagnostic symbol table. Private keys stay local.
