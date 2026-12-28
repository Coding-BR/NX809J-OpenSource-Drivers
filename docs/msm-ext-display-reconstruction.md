# msm-ext-display · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](msm-ext-display-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Candidato offline.** Interface de tela externa Qualcomm. 20/20 entradas de versão, 4/4 CRCs de exportação e 10/10 funções com bytes idênticos. As seções selecionadas e relocações coincidem. Doze verificações simuladas cobrem a validação da interface.



[Fontes](../references/coding-br-msm-ext-display/SOURCE.md) · [Código](../drivers/msm_ext_display/) · [Auditoria](../validation/msm-ext-display-candidate.json) · [Funções](../validation/msm-ext-display-function-comparison.json) · [Seções](../validation/msm-ext-display-runtime-comparison.json) · [Teste local](../validation/msm-ext-display-host-test.txt).

Versão `coding-br-msm-ext-display-1` · Build ID `e3c1f66536698add30b5d78c5e482468acab7c25` · SHA-256 assinado `aa1075697db54af441b69e24d1b465e872a07f8f9d1bec38d3b34a864313a7e7`.

A assinatura PKCS#7 foi verificada com o [certificado público](../certificates/coding-br-msm-ext-display.pem). Os CRCs de importação vieram da tabela diagnóstica dos módulos originais. O prefixo de release de vermagic difere, enquanto os demais campos coincidem. A aceitação pelo kernel e o funcionamento físico permanecem sem teste. Nenhum módulo foi instalado nesta rodada.

Para reproduzir, prepare a [toolchain](../references/android-clang-r536225/SOURCE.md), o kernel e a tabela diagnóstica. Execute com diretório de saída novo

~~~sh
KERNEL_SOURCE=/caminho/kernel KERNEL_OUT=/caminho/build \
SYMVERS=/caminho/simbolos-diagnosticos.symvers STOCK=/caminho/msm_ext_display.ko \
OUT=/caminho/saida-nova TEST_PYTHON=/caminho/venv/bin/python \
bash tools/build_msm_ext_display.sh
~~~

O Python de teste requer pyelftools. A assinatura exige uma chave privada local e o `scripts/sign-file` do kernel. As chaves privadas não são publicadas.

## English

**Offline candidate.** Qualcomm external display interface. 20/20 version entries, 4/4 export CRCs and 10/10 function byte sequences match. Selected sections and relocations match. Twelve simulated checks cover interface validation.



[Sources](../references/coding-br-msm-ext-display/SOURCE.md) · [Code](../drivers/msm_ext_display/) · [Audit](../validation/msm-ext-display-candidate.json) · [Functions](../validation/msm-ext-display-function-comparison.json) · [Sections](../validation/msm-ext-display-runtime-comparison.json) · [Host test](../validation/msm-ext-display-host-test.txt).

The public Coding-BR certificate verified the local PKCS#7 signature. Import CRCs came from the diagnostic table of original modules. The release prefix in vermagic differs while the remaining fields match. Kernel acceptance and physical behavior remain untested. No module was installed in this round. The command above builds locally using the matching toolchain and diagnostic symbol table.
