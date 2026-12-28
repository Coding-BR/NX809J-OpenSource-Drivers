# msm_sysstats · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](msm-sysstats-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada com ABI em revisão.** O módulo coincidiu em 13/13 símbolos de função, 48/48 CRCs de importação e nas seções e relocações verificadas. Foram comparados 2 nomes de exportação. As dependências declaradas coincidem e a assinatura PKCS#7 local Coding-BR foi verificada.

Passaram 9 verificações simuladas de classificação de heaps e callbacks KGSL. A atribuição de qcom_is_dma_buf_file a qcom_dma_heaps foi inferida e a ABI do provedor segue em revisão. A configuração usada zera os campos de swap e vmalloc não exportados. O hardware e a aceitação pelo kernel seguem sem teste. O prefixo de versão de vermagic difere e o BTF não foi gerado por falta de vmlinux. Nada foi instalado ou gravado no smartphone.

## English

**Offline comparison passed with ABI under review.** The module matched 13/13 function symbols, 48/48 import CRCs and the checked sections and relocations. 2 export names were compared. Declared dependencies match and the local Coding-BR PKCS#7 signature was verified.

9 simulated heap classification and kgsl callback checks passed. Ownership of qcom_is_dma_buf_file by qcom_dma_heaps was inferred and the provider ABI remains under review. The configuration used zeros the unexported swap and vmalloc fields. Hardware and kernel acceptance remain untested. The vermagic release prefix differs and BTF was not generated because vmlinux was unavailable. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-msm-sysstats/SOURCE.md) · [Código / Code](../drivers/msm-sysstats/) · [Auditoria / Audit](../validation/msm-sysstats-candidate.json) · [Funções / Functions](../validation/msm-sysstats-functions.json) · [Seções / Sections](../validation/msm-sysstats-runtime.json) · [Certificado / Certificate](../certificates/coding-br-msm-sysstats.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/msm_sysstats.ko OUT=/path/new-output \
TEST_PYTHON=/path/venv/bin/python bash tools/build_msm_sysstats.sh
~~~

Requer Clang Android 19 r536225, arquivos de compilação ARM64, pyelftools e compilador C local. O script gera um candidato sem assinatura. / Requires Android Clang 19 r536225, ARM64 build files, pyelftools and a host C compiler. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-msm-sysstats-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
