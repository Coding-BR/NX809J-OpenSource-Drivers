# wcd_core_dlkm · Reconstrução / Reconstruction

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](wcd-core-dlkm-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline com revisão de ABI pendente.** A compilação usou as quatro unidades do pacote NX809J selecionadas pela configuração V2. Coincidiram 53/53 funções ELF, 57/57 CRCs de importação, 27/27 CRCs de exportação, a dependência pinctrl-msm e as seções e relocações comparadas. A assinatura PKCS#7 local foi verificada com o certificado público Coding-BR. Treze verificações simuladas de seleção de alimentação passaram.

A propriedade de msm_gpio_mpm_wake_set foi inferida da dependência original. O binário do provedor não está na coleta. A sondagem do tipo público reproduziu o CRC original 0xd7c04c7b. O prefixo de versão do vermagic difere, e o BTF não foi gerado. A aceitação pelo kernel e o áudio físico seguem sem teste. Nada foi instalado ou gravado no smartphone.

## English

**Offline match with ABI review pending.** The build used four NX809J source units selected by the V2 configuration. All 53/53 ELF functions, 57/57 import CRCs, 27/27 export CRCs, the pinctrl-msm dependency, and compared sections and relocations matched. The local PKCS#7 signature was verified with the public Coding-BR certificate. Thirteen simulated supply-selection checks passed.

Ownership of msm_gpio_mpm_wake_set was inferred from the stock dependency. The provider binary is absent from the capture. A public type probe reproduced the stock CRC 0xd7c04c7b. The vermagic release prefix differs and BTF was not generated. Kernel acceptance and physical audio remain untested. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-wcd-core/SOURCE.md) · [Código / Code](../drivers/wcd_core_dlkm/) · [Auditoria / Audit](../validation/wcd-core-dlkm-candidate.json) · [Funções / Functions](../validation/wcd-core-dlkm-functions.json) · [Seções / Sections](../validation/wcd-core-dlkm-runtime.json) · [Certificado / Certificate](../certificates/coding-br-wcd-core-dlkm.pem) · [Sondagem / Probe](../validation/btpower-pinctrl-abi-probe.json)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/wcd_core_dlkm.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_wcd_core_dlkm.sh
~~~

Use Clang Android 19 r536225 e pyelftools. O script gera um candidato sem assinatura. / Use Android Clang 19 r536225 and pyelftools. The script produces an unsigned candidate.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-wcd-core-dlkm-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
