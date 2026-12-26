# Verificação funcional no NX809J / Live functional checks

[Evidências / Evidence](../validation/live-functional-check.json) · [Painel / Dashboard](../inventory/device-status.md)

## Português

Em 26 de dezembro de 2026, a única sonda de driver encontrada no Magisk era `nx809j_imem_probe`. Ela foi descarregada e seu diretório removido. O substituto completo `zte_imem_info` continuou respondendo. O arquivo de recuperação da sonda foi preservado localmente em `.build/magisk-removal/`. Não houve reinicialização nem gravação de partições nesta rodada.

O `zte_stats_info` está em `vendor_dlkm` e não era um módulo Magisk. Ele permanece instalado. Sua remoção exigiria preparar e verificar a restauração das imagens correspondentes.

### Resultados

| Driver | Teste no aparelho |
|---|---|
| `zte_sensor_sensitivity` | Oito atributos passaram em leitura, escrita válida e rejeição de valores inválidos. Os valores foram restaurados. O Lab recebeu 81 eventos de aceleração e 4 de giroscópio em quatro segundos. |
| `zte_imem_info` | As interfaces de placa e DDR coincidiram. O símbolo `request_board_id` foi encontrado no módulo. |
| `zlog_exception` | Uma mensagem identificada foi escrita com sucesso. A exportação foi encontrada. A fila compartilhada não foi lida. |
| `zte_stats_info` | Doze rodadas com quatro threads passaram em consultas PID/TGID, contadores, erros e registro e remoção de ouvinte. |

Os quatro módulos estavam `live`. Os hashes dos arquivos e as identidades em execução corresponderam aos registros Coding-BR. SELinux e verity permaneceram enforcing. Verified Boot informou orange.

Os testes de host passaram para 15 fontes, incluindo as sondas. `zte_tpd` continua parcial e sem teste automatizado. Esses testes usam primitivas simuladas. A maior parte das fontes candidatas não foi instalada como substituta no aparelho. A equivalência integral dos quatro módulos ativos também permanece sem comprovação.

### Repetir

A verificação de identidade e interfaces é somente leitura e requer ADB com root para consultar símbolos e o estado do Magisk.

~~~sh
python3 tools/verify_live_drivers.py --adb /caminho/para/adb
python3 tests/run_host.py
~~~

O teste em `tools/test_sensor_sysfs.sh` exige root e os valores padrão. Ele altera temporariamente a calibração e restaura os valores ao sair. Execute apenas quando essa alteração temporária for aceitável. O teste de estatísticas está em `tools/zte_stats_runtime_test.c` e exige compilação com o NDK ARM64. Ele consulta as próprias threads e remove seu ouvinte temporário.

## English

The only driver probe in Magisk was `nx809j_imem_probe`. It was unloaded and its module directory removed. The full IMEM replacement continued responding. A local backup was retained. No reboot or partition writes occurred.

`zte_stats_info` remains in `vendor_dlkm`. It was never the Magisk probe. Restoring the corresponding partition images would require a separate preparation and verification.

All four deployed modules were live with matching file hashes and runtime identities. Sensor attribute writes and event delivery, IMEM reads and export, one labeled log write and the stats multithreaded test passed. Shared log reads and exhaustive behavior remain unverified.

Fifteen host harnesses passed, including probes. `zte_tpd` remains partial without a harness. Host tests model kernel interfaces and do not establish hardware functionality for undeployed candidates. Full equivalence remains unproven. The read-only check and test scope are described above.
