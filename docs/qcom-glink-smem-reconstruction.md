> [Nova comparação offline com provedores de fonte / New offline source-provider comparison](qcom-glink-smem-source-review.md)

# qcom_glink_smem · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Correspondência offline com revisão de ABI pendente.** O driver transporta mensagens GLINK por memória compartilhada.

- 13/13 funções têm bytes idênticos, 35/35 CRCs de importação coincidem e as quatro exportações foram conferidas.
- As seções de execução, relocações, etiquetas de alocação e metadados comparados coincidem.
- Os cinco símbolos importados de `qcom_glink` foram conferidos no módulo original. A origem dos símbolos de `smem` e `qcom_ipc_logging` foi inferida pelos nomes das APIs e dependências do original. Os binários desses dois provedores não estavam na coleta local.
- Duas compilações limpas geraram arquivos idênticos. O prefixo de `vermagic` difere. A candidata está sem assinatura e não foi instalada.
- Aceitação pelo kernel, comunicação com firmware e funcionamento físico permanecem sem teste.

[Fontes](../references/nx809j-qcom-glink-smem/SOURCE.md) · [Código](../drivers/qcom_glink_smem/) · [Auditoria](../validation/qcom-glink-smem-candidate.json) · [Reprodução](../validation/qcom-glink-smem-reproducibility.json)

Para repetir, defina `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `PROVIDER`, `TEST_PYTHON` e `OUT`, depois execute `tools/build_qcom_glink_smem.sh` com uma saída nova. `STOCK` aponta para o módulo original e `PROVIDER` para `qcom_glink.ko`. O script não acessa o telefone.

## English

**Offline match with ABI review pending.** This driver transports GLINK messages through shared memory.

- All 13 functions have identical bytes, all 35 import CRCs match and all four exports were checked.
- Compared runtime sections, relocations, allocation tags and metadata match.
- The five symbols imported from `qcom_glink` were checked against the original module. Ownership by `smem` and `qcom_ipc_logging` was inferred from API names and stock dependencies. Their binaries were absent from the local collection.
- Two clean builds produced identical files. The `vermagic` prefix differs. The candidate is unsigned and was not installed.
- Kernel acceptance, firmware communication and physical behavior remain untested.

[Sources](../references/nx809j-qcom-glink-smem/SOURCE.md) · [Code](../drivers/qcom_glink_smem/) · [Audit](../validation/qcom-glink-smem-candidate.json) · [Reproducibility](../validation/qcom-glink-smem-reproducibility.json)

To repeat, set `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `PROVIDER`, `TEST_PYTHON` and `OUT`, then run `tools/build_qcom_glink_smem.sh` with a new output directory. `STOCK` points to the original module and `PROVIDER` to `qcom_glink.ko`. The script does not access the phone.
