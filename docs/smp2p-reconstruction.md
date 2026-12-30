# smp2p · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Correspondência offline com revisão de ABI pendente.** O driver troca estados e interrupções entre processadores por memória compartilhada.

- As 19/19 funções têm bytes idênticos aos originais. Os 60 CRCs de importação coincidem.
- As seções de execução e relocações comparadas coincidem. As duas diferenças nos números de linha das etiquetas de alocação foram normalizadas e registradas.
- Aliases, licença e dependências coincidem após atribuir símbolos na tabela diagnóstica. A atribuição a `qcom_ipc_logging` e `smem` foi inferida dos nomes das APIs e das dependências do original. Os binários desses provedores não estavam disponíveis na coleta local para conferência direta.
- Duas compilações limpas produziram arquivos idênticos. O prefixo de `vermagic` difere. A candidata está sem assinatura e não foi instalada.
- A aceitação pelo kernel, a comunicação com firmware e o comportamento físico continuam sem teste.

[Fontes](../references/nx809j-smp2p/SOURCE.md) · [Código](../drivers/smp2p/) · [Auditoria](../validation/smp2p-candidate.json) · [Reprodução](../validation/smp2p-reproducibility.json)

Para repetir, defina `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `TEST_PYTHON` e `OUT`, depois execute `tools/build_smp2p.sh` com uma saída nova. O script não acessa o telefone.

## English

**Offline match with ABI review pending.** This driver exchanges state and interrupts between processors through shared memory.

- All 19 functions have identical raw bytes. All 60 import CRCs match.
- Compared runtime sections and relocations match. Two allocation-tag source line differences were normalized and recorded.
- Aliases, license and dependencies match after assigning symbols in the diagnostic table. Ownership by `qcom_ipc_logging` and `smem` was inferred from API names and stock dependency metadata. Their provider binaries were unavailable in the local collection for direct verification.
- Two clean builds produced identical files. The `vermagic` prefix differs. The candidate is unsigned and was not installed.
- Kernel acceptance, firmware communication and physical behavior remain untested.

[Sources](../references/nx809j-smp2p/SOURCE.md) · [Code](../drivers/smp2p/) · [Audit](../validation/smp2p-candidate.json) · [Reproducibility](../validation/smp2p-reproducibility.json)

To repeat, set `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `TEST_PYTHON` and `OUT`, then run `tools/build_smp2p.sh` with a new output directory. The script does not access the phone.

## Revisão offline adicional / Additional offline review

[Comparação com provedores recompilados / Rebuilt-provider comparison](../validation/smp2p-strict-upgrade-candidate.json). Sem instalação nesta revisão. / No installation in this review.
