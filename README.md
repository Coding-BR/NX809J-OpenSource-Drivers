# NX809J Open Source Drivers

Reconstrução experimental de 14 drivers para Android 16 e kernel 6.12.23 ARM64, mais uma variante isolada do IMEM.

**Somente [nx809j_imem_probe](docs/imem.md) foi validado no kernel via Magisk**, em paralelo ao original. Ele leu placa e memória após reinicialização. O substituto completo zte_imem_info permanece sem ensaio no kernel.

| Fonte | Teste local | Estado |
|---|---|---|
| [nx809j_imem_probe](drivers/nx809j_imem_probe/) | PASS | Validado em paralelo via Magisk |
| [zlog_common](drivers/zlog_common/) | PASS | Compilação experimental, sem ensaio físico do candidato |
| [zlog_exception](drivers/zlog_exception/) | PASS | Compilação experimental, sem ensaio físico do candidato |
| [zte_charger_policy](drivers/zte_charger_policy/) | PASS | Compilação experimental, sem ensaio físico do candidato |
| [zte_fingerprint](drivers/zte_fingerprint/) | PASS | Compilação experimental, sem ensaio físico do candidato |
| [zte_imem_info](drivers/zte_imem_info/) | PASS | Lógica testada no Android em espaço de usuário |
| [zte_ir](drivers/zte_ir/) | PASS | Compilação experimental, sem ensaio físico do candidato |
| [zte_led](drivers/zte_led/) | PASS | Compilação experimental, sem ensaio físico do candidato |
| [zte_misc](drivers/zte_misc/) | PASS | Compilação experimental, sem ensaio físico do candidato |
| [zte_power_supply](drivers/zte_power_supply/) | PASS | Compilação experimental, sem ensaio físico do candidato |
| [zte_ramdisk_reboot](drivers/zte_ramdisk_reboot/) | PASS | Compilação experimental, sem ensaio físico do candidato |
| [zte_reboot_ext](drivers/zte_reboot_ext/) | PASS | Compilação experimental, sem ensaio físico do candidato |
| [zte_sensor_sensitivity](drivers/zte_sensor_sensitivity/) | PASS | Compilação experimental, sem ensaio físico do candidato |
| [zte_stats_info](drivers/zte_stats_info/) | PASS | Compilação experimental, sem ensaio físico do candidato |
| [zte_tpd](drivers/zte_tpd/) | Sem suíte | Reconstrução parcial |

## Como verificar

- Execute `python3 tests/run_host.py` na raiz com Python 3 e Clang. A suíte compila cada teste duas vezes e grava os logs em .build/. Veja o [resumo](validation/host.json).
- Para conferir o IMEM instalado, consulte o [guia](docs/imem.md), o [serviço Magisk](magisk/nx809j_imem_probe/service.sh) e o [resultado no aparelho](validation/imem.txt).
- A compilação ARM64 anterior usou referências de símbolos diagnósticas. Os testes locais simulam o hardware. Um PASS não certifica ABI ou segurança de instalação. Os candidatos não são pacotes instaláveis.

## Origem e contribuições

Base em [Coding-BR/zte-kernel-nx809j-drivers](https://github.com/Coding-BR/zte-kernel-nx809j-drivers), com alterações na árvore integrada. Consulte os avisos dos fontes e a [GPL v2](LICENSE).

Para incluir um driver, crie drivers/NOME com fonte, Makefile e testes. Atualize tests/run_host.py e registre as evidências em validation/. Separe compilação, simulação e teste no aparelho. Reserve magisk/NOME para variantes que usam esse mecanismo. Mantenha módulos proprietários, backups e chaves privadas fora do repositório.
