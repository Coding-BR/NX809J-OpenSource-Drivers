# phy-msm-ssusb-qmp · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](phy-msm-ssusb-qmp-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada / passed.** O PHY USB QMP SuperSpeed coincidiu em 14/14 símbolos de função, 42/42 CRCs de importação e nas seções e relocações verificadas. As dependências declaradas coincidem. O módulo não exporta símbolos. Passaram 6 verificações simuladas de callbacks. A assinatura PKCS#7 local Coding-BR foi verificada com o certificado publicado.

O original não declara dependências de outros módulos. Os CRCs de importação coincidiram com a tabela de diagnóstico do kernel.

O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e o funcionamento USB físico seguem sem teste. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed.** The USB QMP SuperSpeed PHY matched 14/14 function symbols, 42/42 import CRCs and the checked sections and relocations. Declared dependencies match. The module exports no symbols. 6 simulated callback checks passed. The local Coding-BR PKCS#7 signature was verified with the published certificate.

The original declares no other module dependencies. Import CRCs matched the diagnostic kernel table.

The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and physical USB behavior remain untested. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-phy-msm-ssusb-qmp/SOURCE.md) · [Código / Code](../drivers/phy-msm-ssusb-qmp/) · [Auditoria / Audit](../validation/phy-msm-ssusb-qmp-candidate.json) · [Funções / Functions](../validation/phy-msm-ssusb-qmp-functions.json) · [Seções / Sections](../validation/phy-msm-ssusb-qmp-runtime.json) · [Certificado / Certificate](../certificates/coding-br-phy-msm-ssusb-qmp.pem)

## Reproduzir / Reproduce

~~~sh
DRIVER=phy-msm-ssusb-qmp KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build \
SYMVERS=/path/diagnostic.symvers STOCK=/path/phy-msm-ssusb-qmp.ko \
PROVIDERS=/path/stock-modules OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_usb_phy.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.
