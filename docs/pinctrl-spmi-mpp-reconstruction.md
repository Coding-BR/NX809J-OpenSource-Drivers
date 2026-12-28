# pinctrl-spmi-mpp · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](pinctrl-spmi-mpp-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** O controlador MPP de pinos dos PMICs Qualcomm apresentou 39/39 entradas de versão e 26/26 funções com bytes iguais aos do original. As seções e relocações selecionadas coincidem após normalizar a ordem dos objetos de leitura. O sufixo anônimo de 92 bytes foi comparado diretamente. As dez entradas de compatibilidade e quantidade de pinos foram verificadas no ELF.

A fonte Linux 6.12.23 contém uma entrada adicional ausente no original. O preparador a remove e acrescenta os metadados Coding-BR. Os CRCs foram obtidos da tabela diagnóstica dos módulos originais. O prefixo de release de vermagic difere. A assinatura PKCS#7 local foi verificada com o certificado público. A aceitação pelo kernel, a configuração dos pinos e os sinais físicos permanecem sem teste. Nada foi instalado ou carregado no smartphone.

[Fontes](../references/linux-pinctrl-spmi-mpp/SOURCE.md) · [Código](../drivers/pinctrl_spmi_mpp/) · [Auditoria](../validation/pinctrl-spmi-mpp-candidate.json) · [Funções](../validation/pinctrl-spmi-mpp-function-comparison.json) · [Seções](../validation/pinctrl-spmi-mpp-runtime-comparison.json) · [Tabela](../validation/pinctrl-spmi-mpp-host-test.txt) · [Certificado](../certificates/coding-br-pinctrl-spmi-mpp.pem).

Para reproduzir com a [toolchain](../references/android-clang-r536225/SOURCE.md) e o kernel preparado

~~~sh
KERNEL_SOURCE=/caminho/kernel KERNEL_OUT=/caminho/build \
SYMVERS=/caminho/simbolos-diagnosticos.symvers STOCK=/caminho/pinctrl-spmi-mpp.ko \
OUT=/caminho/saida-nova TEST_PYTHON=/caminho/venv/bin/python \
bash tools/build_pinctrl_spmi_mpp.sh
~~~

O Python requer pyelftools. Para assinar, use uma chave privada local com `tools/sign_sensor_candidate.py`. A chave privada não é publicada.

## English

**Offline candidate.** The Qualcomm PMIC MPP pin controller matched 39/39 version entries and 26/26 function byte sequences. Selected sections and relocations match after read-only object reordering. The 92-byte anonymous suffix was compared directly. The ten compatible and pin-count entries were checked in the ELF.

Linux 6.12.23 contains one additional entry absent from the original. The preparation script removes it and adds Coding-BR metadata. CRCs came from the diagnostic table of original modules. The vermagic release prefix differs. The local PKCS#7 signature was verified with the public certificate. Kernel acceptance, pin configuration and physical signals remain untested. Nothing was installed or loaded on the phone.

[Sources](../references/linux-pinctrl-spmi-mpp/SOURCE.md) · [Code](../drivers/pinctrl_spmi_mpp/) · [Audit](../validation/pinctrl-spmi-mpp-candidate.json) · [Functions](../validation/pinctrl-spmi-mpp-function-comparison.json) · [Sections](../validation/pinctrl-spmi-mpp-runtime-comparison.json) · [Table](../validation/pinctrl-spmi-mpp-host-test.txt) · [Certificate](../certificates/coding-br-pinctrl-spmi-mpp.pem).

The command above builds locally using pyelftools. Sign with a local private key using `tools/sign_sensor_candidate.py`. Private keys are not published.
