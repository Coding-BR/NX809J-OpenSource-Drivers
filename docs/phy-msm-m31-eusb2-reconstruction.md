# phy-msm-m31-eusb2 · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](phy-msm-m31-eusb2-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline com revisão de ABI pendente / with ABI review pending.** O PHY USB M31 eUSB2 coincidiu em 16/16 símbolos de função, 46/46 CRCs de importação e nas seções e relocações verificadas. As dependências declaradas coincidem. O módulo não exporta símbolos. Passaram 8 verificações simuladas de callbacks. A assinatura PKCS#7 local Coding-BR foi verificada com o certificado publicado.

O provedor de `repeater` foi comparado diretamente. A propriedade de `qcom_scm_io_writel` foi inferida da dependência `qcom-scm`, cujo binário não estava disponível.

O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e o funcionamento USB físico seguem sem teste. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed.** The USB M31 eUSB2 PHY matched 16/16 function symbols, 46/46 import CRCs and the checked sections and relocations. Declared dependencies match. The module exports no symbols. 8 simulated callback checks passed. The local Coding-BR PKCS#7 signature was verified with the published certificate.

The `repeater` provider was compared directly. Ownership of `qcom_scm_io_writel` was inferred from the `qcom-scm` dependency, whose binary was unavailable.

The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and physical USB behavior remain untested. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-phy-msm-m31-eusb2/SOURCE.md) · [Código / Code](../drivers/phy-msm-m31-eusb2/) · [Auditoria / Audit](../validation/phy-msm-m31-eusb2-candidate.json) · [Funções / Functions](../validation/phy-msm-m31-eusb2-functions.json) · [Seções / Sections](../validation/phy-msm-m31-eusb2-runtime.json) · [Certificado / Certificate](../certificates/coding-br-phy-msm-m31-eusb2.pem)

## Reproduzir / Reproduce

~~~sh
DRIVER=phy-msm-m31-eusb2 KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build \
SYMVERS=/path/diagnostic.symvers STOCK=/path/phy-msm-m31-eusb2.ko \
PROVIDERS=/path/stock-modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_usb_phy.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-phy-msm-m31-eusb2-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
