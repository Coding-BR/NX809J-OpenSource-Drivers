# msm_show_resume_irq · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Candidata parcial, somente offline.** O módulo informa interrupções GIC pendentes na retomada e também contém lógica Nubia para eventos de congelamento de processos, Binder e temperatura.

- A base pública Realme cobre o GIC. A análise do original com Ghidra e instruções ARM64 orientou a implementação dos eventos adicionais.
- A emulação comparou 210 cenários de sinais, 160 de conclusão Binder, 480 de transações Binder e 56 de GIC com MMIO simulado. Os 906 passaram no escopo das decisões observadas.
- 5/20 funções originais coincidem em bytes brutos. A comparação de runtime normalizado ainda diverge. Os 41 CRCs de importação originais coincidem com a tabela diagnóstica. A limpeza usa `device_destroy` na classe privada, como no original. Há seis importações adicionais.
- O CRC de `tracepoint_srcu` foi inferido por uma sondagem de tipos locais. O controle `system_wq` coincidiu com a tabela diagnóstica. O CRC de `tracepoint_srcu` do kernel do aparelho continua sem confirmação independente.
- A candidata desfaz registros de hooks e libera recursos na remoção. A inicialização aborta em falhas de recursos, e a escrita inválida em `state` retorna erro. Mensagens de log e detalhes de compilação também podem diferir.
- Não houve instalação, assinatura ou teste físico. A concorrência dos hooks, a entrega real de eventos, o acesso MMIO e a aceitação pelo kernel permanecem sem validação.

[Fontes](../references/nx809j-msm-show-resume-irq/SOURCE.md) · [Código](../drivers/msm_show_resume_irq/) · [Auditoria](../validation/msm-show-resume-irq-trial.json) · [Emulação](../validation/msm-show-resume-irq-emulation.json) · [Sondagem ABI](../validation/msm-show-resume-irq-abi-probe.json) · [Ghidra](../validation/msm-show-resume-irq-ghidra-review.json)

Para reproduzir, defina `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `TEST_PYTHON` e `OUT` com uma pasta de saída nova. Execute `tools/build_msm_show_resume_irq.sh`. O script não acessa o telefone. Dois builds limpos produziram o mesmo SHA-256. O arquivo [de reprodução](../validation/msm-show-resume-irq-reproducibility.json) registra o resultado.

## English

**Partial candidate, offline only.** The module reports pending GIC interrupts on resume and also contains Nubia process-freezer, Binder and thermal event logic.

- The public Realme source supplies the GIC base. Ghidra and ARM64 instruction review of stock informed the additional event implementation.
- Emulation compared 210 signal, 160 Binder completion, 480 Binder transaction and 56 simulated GIC MMIO cases. All 906 passed within the observed decision scope.
- 5/20 stock functions match as raw bytes. Normalized runtime comparison still differs. All 41 stock import CRCs match the diagnostic table. Cleanup uses `device_destroy` for the private class, as in stock. The candidate has six additional imports.
- The `tracepoint_srcu` CRC is inferred from a local type probe. The `system_wq` control matched the diagnostic table. The device kernel's `tracepoint_srcu` CRC remains independently unconfirmed.
- The candidate unregisters hooks and releases resources on removal. Probe aborts on resource failures, and invalid `state` writes return an error. Logs and build details may also differ.
- No installation, signing or physical testing occurred. Real hook concurrency, event delivery, MMIO access and kernel acceptance remain unvalidated.

[Sources](../references/nx809j-msm-show-resume-irq/SOURCE.md) · [Code](../drivers/msm_show_resume_irq/) · [Audit](../validation/msm-show-resume-irq-trial.json) · [Emulation](../validation/msm-show-resume-irq-emulation.json) · [ABI probe](../validation/msm-show-resume-irq-abi-probe.json) · [Ghidra](../validation/msm-show-resume-irq-ghidra-review.json)

To reproduce, set `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `TEST_PYTHON` and `OUT` to a new output directory, then run `tools/build_msm_show_resume_irq.sh`. The script does not access the phone. Two clean builds produced the same SHA-256, as recorded in the [reproducibility report](../validation/msm-show-resume-irq-reproducibility.json).

## Ciclo de vida revisado / Lifecycle review

A fila agora é criada antes da publicação dos atributos sysfs. Em falhas posteriores, os atributos são removidos antes de destruir a fila. A versão anterior falhou na verificação emulada dessa ordem. Passaram 12 casos de ciclo de vida da candidata, incluindo falhas de alocação, mapeamento e registro dos seis hooks, além de remoção após sucesso. A sincronização e os recursos são simulados. / The queue is now created before sysfs attributes are published. On later failures, sysfs is removed before the queue is destroyed. The previous candidate failed the emulated ordering check. Twelve candidate lifecycle cases passed, including allocation, mapping and six hook-registration failures and removal after success. Synchronization and resources are mocked.

[Casos de ciclo de vida / Lifecycle cases](../validation/msm-show-resume-irq-lifecycle.json) · [CRCs](../validation/msm-show-resume-irq-versions.json) · [Funções / Functions](../validation/msm-show-resume-irq-functions.json) · [Runtime](../validation/msm-show-resume-irq-runtime.json)
