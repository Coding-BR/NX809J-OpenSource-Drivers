# Pinctrl Qualcomm / Qualcomm pinctrl

## Português

A cadeia `pinctrl-msm`, `pinctrl-canoe`, `pinctrl-alor` e `pinctrl-chora` foi reconstruída e comparada offline. Nenhum módulo desta rodada foi assinado, instalado ou carregado no aparelho. A aceitação pelo kernel em execução e o comportamento dos pinos físicos continuam sem teste.

| Módulo | Funções com bytes iguais | CRCs importados | CRCs exportados |
|---|---:|---:|---:|
| [pinctrl-msm](../references/nx809j-boot-candidates/pinctrl-msm.json) | 104/104 | 113/113 | 15/15 |
| [pinctrl-canoe](../references/nx809j-boot-candidates/pinctrl-canoe.json) | 3/3 | 8/8 | 0 |
| [pinctrl-alor](../references/nx809j-boot-candidates/pinctrl-alor.json) | 3/3 | 6/6 | 0 |
| [pinctrl-chora](../references/nx809j-boot-candidates/pinctrl-chora.json) | 3/3 | 6/6 | 0 |

O provedor `pinctrl-msm` combina a base Qualcomm do [OnePlus SM8850](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/pinctrl/qcom/pinctrl-msm.c) com as rotinas de diagnóstico GPIO da [base ZTE NX769J](https://github.com/szescxz/android_kernel_nubia_nx769j/blob/90a9c609ce3d7eeeb38d21893555bef0e3598b64/drivers/pinctrl/qcom/pinctrl-msm.c). A comparação do original NX809J orientou a lista de GPIOs ignorados e a inicialização do buffer de diagnóstico. O [gerador](../tools/reconstruct_pinctrl_msm.py) verifica os hashes das duas fontes e reproduz o [arquivo revisado](../candidates/boot/pinctrl-msm/drivers/pinctrl/qcom/pinctrl-msm.c). O código de diagnóstico herdado conserva operações do original que merecem revisão antes de uso em hardware, incluindo a alocação e o tratamento do buffer.

As três topologias usam o provedor compilado da fonte. Em Canoe, a chamada de habilitação de wake do GPIO 35 foi recuperada pela comparação com o binário original. Os 15 CRCs do provedor incluem 13 funções e dois objetos de operações de energia. Os CRCs de `qcom-scm` usados pelo provedor foram obtidos de fonte compilada, com o estado desse provedor registrado no relatório.

Os relatórios de [layout do provedor](../validation/boot-pinctrl-msm-layout.json) e [importações](../validation/boot-pinctrl-msm-import-providers.json) registram as verificações. A comparação normaliza a ordem das funções e os números de linha das tags de alocação, preservando a comparação dos demais bytes das tags e das relocações. A ligação diagnóstica do provedor para verificar o layout usa CRCs de importação do original. O build independente do provedor verifica as importações por fontes compiladas.

No ambiente da [auditoria Kbuild](kbuild-crc-audit.md), execute `python3 tools/reconstruct_pinctrl_msm.py --check`. Para reproduzir cada candidato, defina `KERNEL_SOURCE`, `KERNEL_OUT`, `VENDOR_BOOT`, `BOOT_MANIFEST`, `VENDOR_DLK`, `TEST_PYTHON` e um novo `OUT`, e execute `tools/build_boot_candidate.sh pinctrl-msm` ou o nome da topologia desejada.

## English

The four modules in the table were reconstructed and compared offline. None was signed, installed or loaded in this round. Running-kernel acceptance and physical pin behavior remain untested.

The shared provider combines the pinned OnePlus SM8850 implementation with ZTE NX769J GPIO diagnostics. The NX809J binary comparison guided the GPIO exclusions and diagnostic buffer initialization. The generator checks both source hashes and reproduces the reviewed source. The inherited diagnostic code includes buffer allocation and handling that warrant review before hardware use.

The topology modules use the source-built provider. Canoe restores the GPIO 35 wake call found in the original binary. The provider exports 13 functions and two power-operation objects. The provider's `qcom-scm` CRC source and state are recorded in the reports.

The layout comparison normalizes function order and allocation-tag source line numbers while checking the remaining tag bytes and relocations. A diagnostic link using stock import CRCs is used for the provider layout comparison. The independent provider build verifies imports against compiled sources. The commands above reproduce the checks in the Kbuild audit environment.
