# QMP combo PHY · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](phy-qcom-qmp-combo-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** O PHY combinado USB e DisplayPort coincidiu em 39/39 símbolos de função, 61/61 CRCs de importação e nas seções e relocações verificadas. As dependências declaradas coincidem. O módulo não exporta símbolos. A assinatura PKCS#7 local Coding-BR foi verificada e passaram 18 verificações simuladas de modos, orientação e clocks.

A compilação usa os cabeçalhos QMP da mesma revisão e habilita as opções de SCM e DWC3 necessárias para reproduzir o binário. Os testes de orientação usam registradores simulados.

O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel, o USB e o DisplayPort físicos seguem sem teste. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed.** The combined USB and DisplayPort PHY matched 39/39 function symbols, 61/61 import CRCs and the checked sections and relocations. Declared dependencies match. The module exports no symbols. The local Coding-BR PKCS#7 signature was verified and 18 simulated mode, orientation and clock checks passed.

The build uses QMP headers from the same revision and enables the SCM and DWC3 options needed to reproduce the binary. Orientation tests use simulated registers.

The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and physical USB and DisplayPort behavior remain untested. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-phy-qcom-qmp-combo/SOURCE.md) · [Código / Code](../drivers/phy-qcom-qmp-combo/) · [Auditoria / Audit](../validation/phy-qcom-qmp-combo-candidate.json) · [Funções / Functions](../validation/phy-qcom-qmp-combo-functions.json) · [Seções / Sections](../validation/phy-qcom-qmp-combo-runtime.json) · [Certificado / Certificate](../certificates/coding-br-phy-qcom-qmp-combo.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/phy-qcom-qmp-combo.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_qmp_combo.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.
