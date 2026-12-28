# mpam · Reconstrução / Reconstruction

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](mpam-driver-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Correspondência offline com revisão do provedor pendente.** O módulo controla recursos MPAM por SCMI e troca mensagens de limite de banda com o DSP. As fontes públicas OnePlus SM8850 foram preservadas sem alterações.

A candidata ARM64 coincidiu em 19/19 funções ELF, 14/14 CRCs de importação, 10/10 CRCs de exportação, dependência declarada e seções e relocações normalizadas verificadas. Quinze verificações simuladas de despacho SCMI passaram. A assinatura CMS local Coding-BR foi verificada.

A sondagem do tipo público de `get_qcom_scmi_device` reproduziu o CRC `0x7fbe66c9`. A propriedade do símbolo foi inferida da dependência `qcom_scmi_client`. O binário do provedor não está na coleta. O prefixo de `vermagic` difere e o BTF não foi gerado por falta de `vmlinux`. A aceitação pelo kernel e os controles físicos seguem sem teste. Nada foi instalado ou gravado no smartphone.

## English

**Offline match with provider review pending.** The module controls MPAM resources through SCMI and exchanges bandwidth-limit messages with the DSP. Public OnePlus SM8850 sources were preserved unchanged.

The ARM64 candidate matched 19/19 ELF functions, 14/14 import CRCs, 10/10 export CRCs, the declared dependency, and the checked normalized sections and relocations. Fifteen simulated SCMI dispatch checks passed. The local Coding-BR CMS signature was verified.

A public type probe for `get_qcom_scmi_device` reproduced CRC `0x7fbe66c9`. Symbol ownership was inferred from the `qcom_scmi_client` dependency. The provider binary is absent from the capture. The `vermagic` release prefix differs and BTF was not generated because `vmlinux` was unavailable. Kernel acceptance and physical controls remain untested. Nothing was installed or written to the smartphone.

[Fontes / Sources](../references/nx809j-mpam/SOURCE.md) · [Código / Code](../drivers/mpam/) · [Auditoria / Audit](../validation/mpam-driver-candidate.json) · [Funções / Functions](../validation/mpam-driver-functions.json) · [Seções / Sections](../validation/mpam-driver-runtime.json) · [Sondagem / Probe](../validation/mpam-driver-provider-type-probe.json) · [Certificado / Certificate](../certificates/coding-br-mpam.pem)

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/mpam.ko OUT=/tmp/mpam-review TEST_PYTHON=python3 bash tools/build_mpam.sh

KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/mpam.ko OUT=/tmp/mpam-type-review bash tools/build_mpam_type_probe.sh
~~~

Use pastas novas sem espaços ou parênteses. A sondagem de tipos nunca deve ser carregada. / Use new directories without spaces or parentheses. The type probe must never be loaded.

## Assinatura do ensaio / Trial signature

[Certificado público Coding-BR do ensaio / Trial public certificate](../certificates/coding-br-mpam-driver-trial.pem). A nova assinatura foi verificada antes da instalação. / The new signature was verified before installation.
