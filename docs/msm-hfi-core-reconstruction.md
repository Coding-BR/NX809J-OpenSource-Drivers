# msm_hfi_core · Reconstrução / Reconstruction

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](msm-hfi-core-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline aprovada.** A compilação local coincidiu em 113/113 funções ELF, 94/94 CRCs de importação, 10/10 CRCs de exportação e nas seções e relocações comparadas. A dependência declarada coincide. Sete verificações simuladas dos limites do buffer passaram. A assinatura PKCS#7 local foi verificada com o certificado público Coding-BR.

A fonte fornecida tinha uma chamada de estado de remoteproc ausente no binário coletado. A adaptação de set_power_vote foi conferida pela desmontagem e pela comparação binária. O prefixo de versão do vermagic difere e o BTF não foi gerado. A aceitação pelo kernel e a comunicação com o firmware permanecem sem teste. Nenhum módulo foi instalado ou gravado no smartphone.

## English

**Offline match passed.** The local build matched 113/113 ELF functions, 94/94 import CRCs, 10/10 export CRCs and the compared sections and relocations. The declared dependency list matches. Seven simulated command-buffer boundary checks passed. The local PKCS#7 signature was verified with the public Coding-BR certificate.

The supplied source contained a remoteproc state call absent from the captured binary. The set_power_vote adaptation was checked against disassembly and binary comparison. The vermagic release prefix differs and BTF was not generated. Kernel acceptance and firmware communication remain untested. No module was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-msm-hfi-core/SOURCE.md) · [Código / Code](../drivers/msm_hfi_core/) · [Auditoria / Audit](../validation/msm-hfi-core-candidate.json) · [Funções / Functions](../validation/msm-hfi-core-functions.json) · [Seções / Sections](../validation/msm-hfi-core-runtime.json) · [Certificado / Certificate](../certificates/coding-br-msm-hfi-core.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/msm_hfi_core.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_msm_hfi_core.sh
~~~

Use Clang Android 19 r536225 e pyelftools. O script produz um candidato sem assinatura. / Use Android Clang 19 r536225 and pyelftools. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-msm-hfi-core-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
