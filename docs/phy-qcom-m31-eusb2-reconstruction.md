# Qualcomm M31 eUSB2 · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](phy-qcom-m31-eusb2-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** O driver coincidiu em 12/12 símbolos de função, 37/37 CRCs de importação e nas seções e relocações verificadas. As dependências declaradas coincidem. Não há exportações. A assinatura PKCS#7 local Coding-BR foi verificada e passaram 11 verificações simuladas de callbacks.

O código de referência retorna sucesso após certas falhas de inicialização e ignora uma falha ao habilitar o segundo clock. O [patch opcional](../references/nx809j-phy-qcom-m31-eusb2/fix-clock-error-handling.patch) propaga esses erros e libera o primeiro clock quando necessário. O patch foi compilado e testado com provedores simulados em uma cópia separada. O candidato comparado permanece sem o patch. O acesso aos registradores EUD e os erros de escrita ainda exigem revisão antes de qualquer teste físico.

O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. A aceitação pelo kernel e o comportamento USB físico seguem sem teste. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed.** The driver matched 12/12 function symbols, 37/37 import CRCs and the checked sections and relocations. Declared dependencies match. There are no exports. The local Coding-BR PKCS#7 signature was verified and 11 simulated callback checks passed.

The reference code returns success after some initialization failures and ignores failure when enabling the second clock. The [optional patch](../references/nx809j-phy-qcom-m31-eusb2/fix-clock-error-handling.patch) propagates these errors and releases the first clock when needed. The patch was compiled and tested with simulated providers in a separate copy. The compared candidate remains unpatched. EUD register access and write errors still need review before any physical test.

The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Kernel acceptance and physical USB behavior remain untested. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-phy-qcom-m31-eusb2/SOURCE.md) · [Código / Code](../drivers/phy-qcom-m31-eusb2/) · [Auditoria / Audit](../validation/phy-qcom-m31-eusb2-candidate.json) · [Funções / Functions](../validation/phy-qcom-m31-eusb2-functions.json) · [Seções / Sections](../validation/phy-qcom-m31-eusb2-runtime.json) · [Certificado / Certificate](../certificates/coding-br-phy-qcom-m31-eusb2.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/phy-qcom-m31-eusb2.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_qcom_m31.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.
