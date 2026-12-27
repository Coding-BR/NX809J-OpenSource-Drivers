# BCL SoC · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Correspondência offline.** O módulo monitora o estado de carga da bateria e integra os limites ao subsistema térmico.

- 10/10 funções com bytes idênticos e 20/20 CRCs de importação coincidentes.
- Seções de execução, relocações, metadados e etiquetas de alocação comparados coincidem.
- A fonte OnePlus foi mantida. No cabeçalho térmico, foi removida a chamada `tz->ops.set_trips` durante a mudança para o modo desabilitado. A adaptação reproduz o comportamento observado no módulo original. O verificador reproduz a alteração a partir do cabeçalho fixado.
- Duas compilações limpas produziram arquivos idênticos. O prefixo de `vermagic` difere. A candidata está sem assinatura e não foi instalada. A aceitação pelo kernel e a operação com a bateria continuam sem teste.

[Fontes e hashes](../references/nx809j-core-thermal/SOURCE.md) · [Código](../drivers/bcl_soc/) · [Auditoria](../validation/bcl-soc-candidate.json) · [Reprodução](../validation/bcl-soc-reproducibility.json)

Para repetir, defina `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` e `TEST_PYTHON`. Execute `tools/build_core_thermal_candidate.sh bcl_soc` com uma saída nova. O script não acessa o telefone.

## English

**Offline runtime match.** The module monitors battery state of charge and integrates limits with the thermal subsystem.

- 10/10 functions have identical bytes and 20/20 import CRCs match.
- Compared runtime sections, relocations, metadata and allocation tags match.
- The OnePlus source is unchanged. The thermal header no longer calls `tz->ops.set_trips` when switching to disabled mode. This adaptation reproduces the behavior observed in the original module. The verifier reproduces the change from the pinned header.
- Two clean builds produced identical files. The `vermagic` prefix differs. The candidate is unsigned and was not installed. Kernel acceptance and battery operation remain untested.

[Sources and hashes](../references/nx809j-core-thermal/SOURCE.md) · [Code](../drivers/bcl_soc/) · [Audit](../validation/bcl-soc-candidate.json) · [Reproducibility](../validation/bcl-soc-reproducibility.json)

To repeat, set `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `OUT` and `TEST_PYTHON`. Run `tools/build_core_thermal_candidate.sh bcl_soc` with a new output directory. The script does not access the phone.
