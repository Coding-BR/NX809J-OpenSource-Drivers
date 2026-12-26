# NX809J Open Source Drivers

[English](#english) · [Português](#portugues)

## English

[Browse all 305 vendor modules](inventory/en.md) · [CSV](inventory/vendor_dlkm.csv) · [Method](inventory/README.md#english)

13 same-name candidates · 292 without a matching candidate in this repository.

**Driver reconstruction is incomplete.** The 14 candidates listed below cover only part of the NX809J. Work on `zte_tpd` is still partial. The isolated IMEM probe is a test variant of one candidate.

The device inventory found **305 kernel module files** in `vendor_dlkm` and **103** in `system_dlkm`. These counts exclude modules in boot images. They do not tell us how many drivers require reconstruction. Some may already have public source code in Linux, Android GKI or Qualcomm projects.

We still need to inventory the boot images, match modules to available source code and compare builds with the original binaries. Until then, **the number of drivers that still need reconstruction is unknown**.

The isolated [IMEM probe](docs/imem.md) and [sensor probe](docs/sensor-sensitivity.md) have been validated alongside the original modules through Magisk. Full driver replacement and physical sensor integration remain unverified.

| Source | Host test | Status |
|---|---|---|
| [nx809j_imem_probe](drivers/nx809j_imem_probe/) | PASS | Validated alongside the original via Magisk |
| [zlog_common](drivers/zlog_common/) | PASS | Experimental build, candidate untested on hardware |
| [zlog_exception](drivers/zlog_exception/) | PASS | Experimental build, candidate untested on hardware |
| [zte_charger_policy](drivers/zte_charger_policy/) | PASS | Experimental build, candidate untested on hardware |
| [zte_fingerprint](drivers/zte_fingerprint/) | PASS | Experimental build, candidate untested on hardware |
| [zte_imem_info](drivers/zte_imem_info/) | PASS | Logic tested in Android userspace |
| [zte_ir](drivers/zte_ir/) | PASS | Experimental build, candidate untested on hardware |
| [zte_led](drivers/zte_led/) | PASS | Experimental build, candidate untested on hardware |
| [zte_misc](drivers/zte_misc/) | PASS | Experimental build, candidate untested on hardware |
| [zte_power_supply](drivers/zte_power_supply/) | PASS | Experimental build, candidate untested on hardware |
| [zte_ramdisk_reboot](drivers/zte_ramdisk_reboot/) | PASS | Experimental build, candidate untested on hardware |
| [zte_reboot_ext](drivers/zte_reboot_ext/) | PASS | Experimental build, candidate untested on hardware |
| [zte_sensor_sensitivity](drivers/zte_sensor_sensitivity/) | PASS | [Lifecycle and sysfs reviewed](docs/sensor-sensitivity.md), device probe tested |
| [zte_stats_info](drivers/zte_stats_info/) | PASS | Experimental build, candidate untested on hardware |
| [zte_tpd](drivers/zte_tpd/) | No test suite | Partial reconstruction |

### Sensor investigation

[Consumer investigation](docs/consumer-investigation.md) · [NX809J Sensor Game](https://github.com/Coding-BR/NX809J-Sensor-Game)

### Device lab

[NX809J Lab prototype](lab-app/README.md) provides a USB client and a debug Android app for reading known sensor attributes and testing the isolated probe. Version 0.3.2 provides a headless, read-only service with automatic USB startup. The ROM blocked autostart during an update; a reboot test found the service stopped until USB bootstrap. Earlier version 0.2.0 passed isolated write-and-restore tests and physical sensor sampling.

### How to verify

- Run `python3 tests/run_host.py` from the repository root with Python 3 and Clang. The suite builds each test twice and saves logs in .build/. See the [results](validation/host.json).
- To check an existing IMEM installation, see the [guide in Portuguese](docs/imem.md), [Magisk service](magisk/nx809j_imem_probe/service.sh) and [device results](validation/imem.txt).
- The previous ARM64 build used diagnostic symbol references. Host tests simulate hardware. A PASS does not certify ABI compatibility or safe installation. These candidates are not installable packages.

### Source and contributions

Based on [Coding-BR/zte-kernel-nx809j-drivers](https://github.com/Coding-BR/zte-kernel-nx809j-drivers), with changes from the integration tree. See the source notices and [GPL v2](LICENSE).

To contribute a driver, create drivers/NAME with source, Makefile and tests. Update tests/run_host.py and record evidence in validation/. Report builds, simulations and device tests separately. Use magisk/NAME for Magisk variants. Keep proprietary modules, backups and private keys out of the repository.

[Português ↓](#portugues)

<a id="portugues"></a>
## Português

[Consultar os 305 módulos do fornecedor](inventory/pt.md) · [CSV](inventory/vendor_dlkm.csv) · [Método](inventory/README.md)

13 candidatos com o mesmo nome · 292 sem candidato correspondente neste repositório.

**A reconstrução dos drivers está incompleta.** Os 14 candidatos listados abaixo cobrem apenas parte do NX809J. A reconstrução do `zte_tpd` ainda é parcial. A variante isolada do IMEM serve para testar um desses candidatos.

O levantamento no aparelho encontrou **305 arquivos de módulos** em `vendor_dlkm` e **103** em `system_dlkm`. Essas contagens excluem os módulos das imagens de inicialização. Parte dos módulos pode já ter código-fonte público em projetos do Linux, do Android GKI ou da Qualcomm.

Ainda precisamos inventariar as imagens de inicialização, identificar os fontes disponíveis para cada módulo e comparar os resultados de compilação com os binários originais. Até lá, **não sabemos quantos drivers ainda precisam de reconstrução**.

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
| [zte_sensor_sensitivity](drivers/zte_sensor_sensitivity/) | PASS | [Ciclo de vida e sysfs revisados](docs/sensor-sensitivity.md), variante testada no aparelho |
| [zte_stats_info](drivers/zte_stats_info/) | PASS | Compilação experimental, sem ensaio físico do candidato |
| [zte_tpd](drivers/zte_tpd/) | Sem suíte | Reconstrução parcial |

### Investigação dos sensores

[Investigação dos consumidores](docs/consumer-investigation.md) · [NX809J Sensor Game](https://github.com/Coding-BR/NX809J-Sensor-Game)

### Laboratório no aparelho

O [protótipo NX809J Lab](lab-app/README.md) inclui cliente USB e aplicativo Android de depuração para ler atributos conhecidos e testar a variante isolada. A versão 0.3.2 oferece serviço sem interface, somente leitura e início automático pelo cliente USB. A ROM bloqueou a autoinicialização durante uma atualização. No teste após reiniciar, o serviço permaneceu parado até a ativação pelo cliente USB. A versão 0.2.0 passou nos testes de escrita com restauração na variante isolada e de coleta dos sensores.

### Como verificar

- Execute `python3 tests/run_host.py` na raiz com Python 3 e Clang. A suíte compila cada teste duas vezes e grava os logs em .build/. Veja o [resumo](validation/host.json).
- Para conferir o IMEM instalado, consulte o [guia](docs/imem.md), o [serviço Magisk](magisk/nx809j_imem_probe/service.sh) e o [resultado no aparelho](validation/imem.txt).
- A compilação ARM64 anterior usou referências de símbolos diagnósticas. Os testes locais simulam o hardware. Um PASS não certifica ABI ou segurança de instalação. Os candidatos não são pacotes instaláveis.

### Origem e contribuições

Base em [Coding-BR/zte-kernel-nx809j-drivers](https://github.com/Coding-BR/zte-kernel-nx809j-drivers), com alterações na árvore integrada. Consulte os avisos dos fontes e a [GPL v2](LICENSE).

Para incluir um driver, crie drivers/NOME com fonte, Makefile e testes. Atualize tests/run_host.py e registre as evidências em validation/. Separe compilação, simulação e teste no aparelho. Reserve magisk/NOME para variantes que usam esse mecanismo. Mantenha módulos proprietários, backups e chaves privadas fora do repositório.

[English ↑](#english)
