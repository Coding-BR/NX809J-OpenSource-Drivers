# pcie-pdc · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

> **Ensaio no aparelho / Device trial** — [Boot e identidade confirmados / Boot and identity verified](pcie-pdc-device-trial.md). A avaliação offline abaixo precede o ensaio. / The offline assessment below predates the trial.

## Português

**Comparação offline aprovada.** As 5/5 funções, os 9/9 CRCs de importação e a exportação de `pcie_pdc_cfg_irq` coincidem. As seções e relocações comparadas coincidem. A assinatura PKCS#7 local foi verificada.

Foram executados 105 cenários ARM64 com memória e registradores simulados. Eles cobrem os cinco mapas de SoC, tipos de interrupção, habilitação, desabilitação, GPIO desconhecido e falhas de registro. Nenhum acesso ao smartphone ocorreu.

**Limitação importante.** O original verifica apenas ponteiro nulo após `devm_platform_ioremap_resource`. A API também pode retornar `ERR_PTR`. Na simulação desse retorno, o original e o candidato continuam o registro. Isso pode deixar uma base inválida para acesso posterior. Uma correção desse comportamento exigiria revisão separada e deixaria de coincidir com o original. A aceitação pelo kernel e o hardware continuam sem teste.

[Fontes](../references/nx809j-pcie-pdc/SOURCE.md) · [Código](../drivers/pcie-pdc/) · [Auditoria](../validation/pcie-pdc-candidate.json) · [Funções](../validation/pcie-pdc-function-comparison.json) · [Seções](../validation/pcie-pdc-runtime-comparison.json) · [Emulação](../validation/pcie-pdc-emulation.json) · [Certificado](../certificates/coding-br-pcie-pdc.pem)

## English

**Offline comparison passed.** All 5/5 functions, 9/9 import CRCs and the `pcie_pdc_cfg_irq` export match. Compared sections and relocations match. The local PKCS#7 signature was verified.

The 105 ARM64 scenarios used synthetic memory and registers. They cover five SoC maps, interrupt types, enable and disable, unknown GPIOs and probe failures. No smartphone access occurred.

**Important limitation.** The original only checks for a null pointer after `devm_platform_ioremap_resource`. The API can also return an `ERR_PTR`. In that simulated case both original and candidate continue probing, which can leave an invalid base for later access. Fixing this behavior requires separate review and would differ from the original. Kernel acceptance and hardware remain untested.

[Sources](../references/nx809j-pcie-pdc/SOURCE.md) · [Code](../drivers/pcie-pdc/) · [Audit](../validation/pcie-pdc-candidate.json) · [Functions](../validation/pcie-pdc-function-comparison.json) · [Sections](../validation/pcie-pdc-runtime-comparison.json) · [Emulation](../validation/pcie-pdc-emulation.json) · [Certificate](../certificates/coding-br-pcie-pdc.pem)

## Build

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/build SYMVERS=/path/diagnostic.symvers \
STOCK=/path/pcie-pdc.ko OUT=/path/new-output TEST_PYTHON=/path/venv/bin/python \
bash tools/build_pcie_pdc.sh
~~~

Use Android Clang 12833971 and Python with pyelftools and Unicorn. The build produces an unsigned candidate. The private signing key remains local.
