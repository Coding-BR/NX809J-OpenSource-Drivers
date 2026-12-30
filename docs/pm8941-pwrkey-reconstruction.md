# pm8941-pwrkey · Reconstrução / Reconstruction

[Português](#português) · [English](#english)

## Português

**Parcial, sem instalação.** O driver recebe eventos da tecla de energia e da tecla resin do PMIC. A candidata inclui inicialização, interrupções, notificação de reinício, gerenciamento de energia e a política Nubia de pressão longa.

- Os 48 CRCs de importação do original coincidem com a candidata compilada usando a tabela diagnóstica local. Os aliases e a licença coincidem.
- Foram aprovados 455 cenários comparativos em emulação ARM64 com serviços do kernel simulados. Outros quatro casos confirmam uma diferença deliberada na entrada do temporizador. Eles cobrem inicialização, interrupções, notificações, energia, pressão longa e caminhos de sucesso e falha do probe. Um teste adicional verifica a limpeza da candidata quando o registro da ação falha.
- 13/13 prefixos KCFI emitidos coincidem entre 15 funções examinadas. `pm8941_pwrkey_hw_init` e `vendor_mod_ponreg` não têm prefixo. Os cenários comparam também formatos e argumentos das mensagens e os parâmetros da espera do notificador. Duas compilações limpas geraram o mesmo SHA-256.
- 10/15 funções originais têm bytes idênticos na comparação bruta. Essa comparação não normaliza relocations. As seções de código e strings ainda diferem.
- A candidata acrescenta limpeza gerenciada do timer e do trabalho assíncrono após a liberação da interrupção. Isso adiciona três importações. Na compilação atual, `vermagic`, licença e aliases coincidem. A dependência `kmparam` do original não aparece na candidata; a resolução do provedor permanece pendente.
- A aceitação pelo kernel, a concorrência real, a suspensão física e o comportamento no aparelho continuam sem validação. Não houve assinatura ou instalação.

[Fontes](../references/nx809j-pm8941-pwrkey/SOURCE.md) · [Código](../drivers/pm8941_pwrkey/) · [Auditoria](../validation/pm8941-pwrkey-trial.json) · [KCFI](../validation/pm8941-pwrkey-kcfi.json) · [Emulação](../validation/pm8941-pwrkey-emulation.json) · [Reprodução](../validation/pm8941-pwrkey-reproducibility.json)

Para repetir localmente, defina `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `TEST_PYTHON` e `OUT` e execute `tools/build_pm8941_pwrkey.sh`. Use uma pasta de saída nova. O script não acessa o smartphone.

## English

**Partial, without installation.** This driver reports PMIC power and resin key events. The candidate includes initialization, interrupts, reboot notification, power management and Nubia's long-press policy.

- All 48 stock import CRCs match the candidate built against the local diagnostic symbol table. Aliases and license match.
- 455 comparative ARM64 scenarios passed with mocked kernel services. Four additional cases confirm an intentional timer-entry difference. They cover initialization, interrupts, notifications, power, long presses and probe success and failure paths. One additional test checks candidate cleanup when action registration fails.
- All 13 emitted KCFI prefixes match across 15 examined functions. `pm8941_pwrkey_hw_init` and `vendor_mod_ponreg` have no prefix. Scenarios also compare diagnostic formats and arguments and the notifier sleep parameters. Two clean builds produced the same SHA-256.
- 10/15 stock functions have identical raw bytes. This comparison does not normalize relocations. Code and string sections still differ.
- The candidate adds managed timer and work cleanup after IRQ release. This adds three imports. In the current build, `vermagic`, license and aliases match. Stock lists `kmparam` as a dependency and the candidate does not. Provider resolution remains open.
- Kernel acceptance, real concurrency, physical suspend and device behavior remain untested. No signing or installation occurred.

[Sources](../references/nx809j-pm8941-pwrkey/SOURCE.md) · [Code](../drivers/pm8941_pwrkey/) · [Audit](../validation/pm8941-pwrkey-trial.json) · [Emulation](../validation/pm8941-pwrkey-emulation.json) · [Reproducibility](../validation/pm8941-pwrkey-reproducibility.json)

To repeat locally, set `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK`, `TEST_PYTHON` and `OUT`, then run `tools/build_pm8941_pwrkey.sh` with a new output directory. The script does not access the phone.

## Revisão do temporizador / Timer review

No original, `zte_set_timer` escreve em `timer->expires` antes de chamar `mod_timer`. A candidata deixa essa atualização para a API do kernel. Em Linux v6.12, a API pode retornar imediatamente quando o temporizador pendente já contém o vencimento solicitado. Isso pode impedir o reagendamento esperado se o campo for alterado diretamente. Os quatro casos emulados observam o valor na entrada da API, com HZ=250. A roda de temporizadores e a concorrência reais não foram testadas. / Stock writes `timer->expires` before calling `mod_timer`. The candidate delegates the update to the kernel API. Linux v6.12 may return early when a pending timer already has the requested expiry, so a direct write can prevent the intended requeue. Four emulated cases observe the value at API entry with HZ=250. The real timer wheel and concurrency remain untested.

[Ghidra](../validation/pm8941-pwrkey-ghidra-review.json) · [Fontes do temporizador / Timer sources](../references/nx809j-pm8941-pwrkey/SOURCE.md#timer-behavior-reviewed--comportamento-do-temporizador-consultado)

## Fonte adicional consultada / Additional source reviewed

A versão [Realme](../references/nx809j-realme-source-review/pm8941-pwrkey.c) não contém a política de pressão longa da candidata anterior. O relatório parcial permanece válido. / The Realme version lacks the previous candidate’s vendor long-press policy. The partial report remains in effect. [Proveniência / Provenance](../references/nx809j-realme-source-review/SOURCE.md).


## 2026-12-30 · Ensaio preparado / Trial prepared

Duas compilações idênticas passaram nos 460 casos simulados e nos 48 CRCs originais. A assinatura e as imagens locais passaram na pré-verificação. O original permanece vinculado a `pwrkey` e `resin`. O teste da tecla física permanece pendente. [Ensaio](pm8941-pwrkey-device-trial.md). / The original remains active and bound. Physical key behavior is unverified.
