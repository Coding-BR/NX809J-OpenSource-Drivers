# qcom_spss · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Comparação offline aprovada com ABI em revisão.** O módulo coincidiu em 23/23 símbolos de função, 74/74 CRCs de importação, 2/2 exportações e nas seções e relocações verificadas. As dependências coincidem e a assinatura PKCS#7 local Coding-BR foi verificada.

Passaram 6 verificações simuladas de leitura de tamanho da imagem SPSS. A função original armazena o endereço do registrador em 32 bits, com truncamento observado na simulação para endereços acima de 4 GiB. A atribuição dos símbolos QMP, SCM e MDT foi inferida e as ABIs dos provedores seguem em revisão.

O hardware e a aceitação pelo kernel seguem sem teste. O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed with ABI under review.** The module matched 23/23 function symbols, 74/74 import CRCs, 2/2 exports and the checked sections and relocations. Dependencies match and the local Coding-BR PKCS#7 signature was verified.

6 simulated SPSS image-size read checks passed. The original function stores the register address in 32 bits, with truncation observed in simulation for addresses above 4 GiB. QMP, SCM and MDT symbol ownership was inferred and the provider ABIs remain under review.

Hardware and kernel acceptance remain untested. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-qcom-spss/SOURCE.md) · [Código / Code](../drivers/qcom-spss/) · [Auditoria / Audit](../validation/qcom-spss-candidate.json) · [Funções / Functions](../validation/qcom-spss-functions.json) · [Seções / Sections](../validation/qcom-spss-runtime.json) · [Certificado / Certificate](../certificates/coding-br-qcom-spss.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/qcom_spss.ko OUT=/path/new-output PROVIDER_DIR=/path/providers \
TEST_PYTHON=/path/venv/bin/python bash tools/build_qcom_spss.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.
