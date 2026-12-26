# zte_misc · Plano de validação / Validation plan

## Resultado local

Os três CRCs exportados coincidem com o módulo original. A declaração compartilhada em [zte_misc.h](../drivers/zte_misc/zte_misc.h) usa cinco ponteiros, com tamanho de 40 bytes em ARM64. O quarto campo é um callback `free(void *)`. O registro copia esse ponteiro e o argumento. A implementação atual não invoca o callback de liberação.

A declaração foi inferida a partir da análise do binário e de referências históricas públicas. O [header Nubia SM8550](https://github.com/nubia-8550-kernel/kernel_platform_msm-kernel/blob/8de9d7cd9c27d419b33569e2d0480a40911afb68/include/vendor/common/zte_misc.h#L19-L33) e o [header ZW20](https://github.com/deadman96385/android_kernel_zte_zw20/blob/5d84c28f65c60f514e1ade3b7cb7a760d3a427d7/drivers/power/zte_misc.h#L37-L49) serviram de referência. A compilação com `gendwarfksyms` confirmou os CRCs. Os nomes e tipos inferidos ainda precisam de validação funcional no aparelho.

| Exportação | CRC original e candidato |
|---|---|
| zte_misc_register_callback | 0xfd820cec |
| zte_misc_get_node_val | 0x61792b78 |
| zte_poweroff_charging_status | 0x7851be11 |

Os três prefixos KCFI coincidem. Os consumidores originais solicitam os CRCs esperados. Os testes de host, sanitizadores e cenários ARM64 em emulação passaram. A emulação inclui callbacks reais de `zlog_test` e `zte_charger_policy` com valores mantidos. O teste com `qti_battery_charger` cobre versões e prefixos, sem ensaio funcional completo.

## Ordem de trabalho

1. **Preservar a referência**. Guardar hashes dos módulos originais, configuração e identificação do kernel. A [sondagem anterior](../validation/zte-misc-device-abi-probe.json) registra os arquivos do aparelho.
2. **Reproduzir o build**. Gerar o módulo com o header compartilhado e comparar CRCs, KCFI, imports, classe de exportação e namespace. Os resultados atuais estão em [versões](../validation/zte-misc-current-versions.json), [KCFI](../validation/zte-misc-current-kcfi.json) e [dependências](../validation/zte-misc-current-dependencies.json).
3. **Completar a compatibilidade de build**. Obter ou reproduzir a configuração e os artefatos do kernel correspondente ao aparelho. Conferir `vermagic`, símbolos adicionais e versões com dados independentes. A compilação atual usa uma tabela diagnóstica, não possui o Module.symvers completo do kernel e omite BTF. O `vermagic` do candidato coincide com o kernel em execução. O arquivo original em disco usa outro identificador. Veja a [auditoria de identificação](zte-misc-build-identity.md).
4. **Validar comportamento e duração**. Ampliar os testes para o quarto campo, concorrência, descarregamento e falhas de registro. O caminho de leitura da bateria foi comparado em emulação. A origem de uma resistência válida continua desconhecida. A [comparação de ciclo de vida](zte-misc-callback-lifetime.md) reproduziu riscos de publicação e remoção. Planejar a validação dos consumidores antes de alterar a interface. Manter os resultados de [emulação](../validation/zte-misc-current-emulation.json) e [consumidores](../validation/zte-misc-current-consumers.json).
5. **Preparar ensaio no aparelho**. Mapear dependências e efeitos sobre carregamento e energia. Planejar recuperação pelo TWRP com cópias verificadas no PC. Definir critérios de interrupção e restauração antes de solicitar autorização específica para gravação ou substituição.
6. **Validar no aparelho quando autorizado**. Verificar carregamento, logs, leitura dos nós e comportamento de energia. Registrar resultados físicos e restaurar o original se houver falhas. Nenhuma instalação foi realizada nesta etapa.

## Reproduzir

`tools/build_zte_misc_review.sh` recebe `KERNEL_SOURCE`, `KERNEL_OUT`, `SYMVERS`, `STOCK` e `OUT`. Use uma pasta de saída nova. O script compila e compara arquivos locais. As ferramentas de emulação e seus requisitos estão em [revisão do driver](zte-misc-review.md).

## English

The three exported CRCs and KCFI prefixes match in the local build. The shared header follows the inferred five-pointer layout, including the release callback at offset 24. Consumer version checks, host tests, sanitizers and selected ARM64 emulation scenarios passed.

1. Preserve original module hashes and device configuration.
2. Reproduce the build and compare versions, KCFI, imports and export classes.
3. Obtain matching kernel build artifacts and verify vermagic and independent symbol versions. The current build uses diagnostic symbols and lacks BTF. Candidate vermagic matches the running kernel; the stock file reports a different release.
4. Extend lifecycle, concurrency and battery input tests.
5. Prepare a recovery plan and verified backups before requesting authorization for device changes.
6. After authorization, test loading and hardware behavior, collect logs and restore on failure.

The candidate remains uninstalled and physical behavior remains unverified.
