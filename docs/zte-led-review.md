# zte_led · Auditoria de firmware / Firmware audit

Registro histórico do candidato ensaiado. A fonte atual contém uma correção posterior de inicialização. / Historical review of the trial candidate. Current source includes a later startup fix. [Correção / Fix](zte-led-wake-fix.md).

[Dados / Data](../validation/zte-led-review.json) · [Firmware](../validation/zte-led-firmware-audit.json) · [Traces](../validation/zte-led-flash-trace.json) · [Fonte / Source](../drivers/zte_led/) · [Certificado / Certificate](../certificates/coding-br-zte-led.pem) · [Imagem / Image](zte-led-image-preflight.md)

## Português

**Estado: candidato experimental instalado em ensaio e revertido após falhas RGB.** Veja o [resultado do ensaio e da restauração](zte-led-deployment.md). O módulo controla o LED RGB Awinic AW22XXX por I²C. O painel mostra separadamente o estado observado no aparelho.

### Resultados

- A desmontagem do módulo original mostrou uma soma de bytes para o checksum do firmware. Corrigimos o cálculo, inclusive para tamanhos ímpares. O arquivo real do aparelho passou no parser C e na verificação do cabeçalho.
- Foram lidos 159 arquivos de configuração do aparelho por ADB. Todos usam pares de bytes, seleção de página 0 e os registradores 2, 4, 5, 6, 9, 11 e 12. A auditoria não encontrou os registradores de controle de flash identificados na sequência de programação. Essa análise de registradores é heurística.
- Por padrão, a programação de flash e a escrita direta pelo atributo `reg` ficam bloqueadas. Configurações fora das páginas e registradores observados são rejeitadas antes de qualquer escrita. A opção de carga `allow_firmware_flash=1` libera esses caminhos experimentais.
- A programação verifica cada transferência, interrompe no primeiro erro ou envio parcial e tenta sair do modo de programação. Uma falha após o apagamento pode deixar o controlador incompleto.
- Um mutex protege toda a pré-verificação e a programação contra acessos I²C e resets concorrentes. A aplicação de cada configuração também mantém o mutex durante a sequência. O encerramento cancela o timer, a thread e os trabalhos antes da liberação.
- Seis tamanhos de payload produziram tráfego I²C simulado idêntico ao candidato anterior `aede717` no caminho de sucesso. Testes de falha cobrem status inesperado, erro de barramento e transferência parcial. Testes com pthreads verificam a exclusão de escrita e reset durante a programação simulada.

### Limites

O build ARM64 e a assinatura CMS local passaram. Dos 62 imports originais, 61 mantêm os CRCs na tabela diagnóstica. `request_firmware_nowait` foi substituído por `request_firmware`. A tabela completa do fabricante e `vmlinux` estão indisponíveis. O compilador e o `vermagic` diferem. A confiança da assinatura pelo kernel não foi demonstrada.

Os testes usam I²C e primitivas do kernel simulados. Ainda faltam validar geometria de flash, recuperação após falha, vinculação/desvinculação, suspensão e o LED físico. Sequências comuns de controle fora da configuração ainda podem intercalar operações entre transações individuais. **Não instalar o candidato nem habilitar a gravação no aparelho sem autorização específica.** Os arquivos de firmware coletados em modo somente leitura permanecem locais e não foram publicados.

## English

**Status: experimental candidate installed for a trial and rolled back after RGB failures.** See the [trial and rollback record](zte-led-deployment.md). The module controls the Awinic AW22XXX RGB LED over I²C. The dashboard separately reports the observed device state.

### Results

- Disassembly of the original module showed a byte sum for the firmware checksum. The calculation now handles odd sizes. The actual device image passed the C parser and header checks.
- ADB read 159 configuration files from the device. All use byte pairs, page 0 and registers 2, 4, 5, 6, 9, 11 and 12. The audit found none of the flash control registers identified in the programming sequence. This register analysis is heuristic.
- Flash programming and direct writes through the `reg` attribute are blocked by default. Configurations outside the observed pages and registers are rejected before any write. The load option `allow_firmware_flash=1` enables these experimental paths.
- Programming checks each transfer, stops on the first error or short write and attempts to exit programming mode. A failure after erase can leave the controller incomplete.
- A mutex protects the full precheck and programming sequence from concurrent I²C accesses and resets. Each configuration sequence also holds the mutex. Shutdown cancels the timer, thread and work before freeing state.
- Six payload sizes produced identical simulated I²C traffic to the previous candidate `aede717` on the success path. Fault tests cover unexpected status, bus errors and short transfers. Pthread tests check exclusion of writes and resets during simulated programming.

### Limits

The ARM64 build and local CMS verification passed. Of 62 original imports, 61 retain matching CRCs in the diagnostic table. `request_firmware_nowait` was replaced by `request_firmware`. The full vendor table and `vmlinux` are unavailable. The compiler and `vermagic` differ. Kernel signature trust remains unverified.

Tests use simulated I²C and kernel primitives. Flash geometry, failure recovery, bind/unbind, suspend and the physical LED still need validation. Ordinary control paths outside configuration can still interleave between individual transactions. **Do not install the candidate or enable programming on the device without specific authorization.** Read-only firmware copies remain local and were not published.

## Repetir / Reproduce

~~~sh
mkdir -p .build
gcc -std=gnu11 -O1 -g -DZTE_LED_THREADED_TEST -pthread \
  -fsanitize=address,undefined -fno-omit-frame-pointer \
  drivers/zte_led/tests/host_test.c -o .build/zte-led-threaded
UBSAN_OPTIONS=halt_on_error=1 .build/zte-led-threaded
python3 tools/compare_zte_led_flash_trace.py
python3 tests/run_host.py
~~~

Para validar cópias locais autorizadas / To validate authorized local copies

~~~sh
ZTE_LED_FIRMWARE_FILE=/path/to/aw22xxx_fw.bin \
ZTE_LED_CONFIG_DIR=/path/to/collected-files .build/zte-led-threaded
python3 tools/audit_zte_led_firmware.py /path/to/collected-files
~~~

Para compilar ARM64 / To build ARM64

~~~sh
KERNEL_SOURCE=/path/to/kernel KERNEL_OUT=/path/to/output \
SYMVERS=/path/to/diagnostic.symvers STOCK=/path/to/zte_led.ko \
OUT=/tmp/zte-led-review-new tools/build_zte_led_review.sh
~~~
