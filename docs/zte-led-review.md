# zte_led · Revisão local / Local review

[Dados / Data](../validation/zte-led-review.json) · [Fonte / Source](../drivers/zte_led/) · [Certificado público / Public certificate](../certificates/coding-br-zte-led.pem)

## Português

**Estado: candidato experimental, sem instalação ou teste no aparelho.** O módulo controla o LED RGB Awinic AW22XXX por I²C. A revisão foi feita sobre a fonte candidata existente e o módulo original coletado. O painel mostra separadamente o estado observado do aparelho.

A compilação ARM64 terminou. Os 62 símbolos importados pelo original têm CRCs iguais na tabela diagnóstica usada. O candidato acrescenta `scnprintf` e nenhum dos módulos exporta símbolos. A tabela inclui uma ponte experimental para os símbolos zlog. Não dispomos da tabela completa do fabricante nem de `vmlinux`. O compilador e o `vermagic` diferem dos originais. Esses resultados não comprovam aceitação pelo kernel.

Os testes locais do LED passaram com ASan e UBSan. A suíte do projeto teve 14 aprovações e o `zte_tpd` permanece sem teste. A revisão passou a validar tamanho, checksum e limites do cabeçalho de firmware antes da cópia. A saída de parâmetros via sysfs agora respeita o tamanho do buffer. Os testes incluem entradas truncadas, tamanho excessivo e checksum inválido.

### Pendências antes de testar no aparelho

A remoção atual não cancela o temporizador, não aguarda os trabalhos e não sincroniza os callbacks de `request_firmware_nowait`. Eles podem acessar a estrutura depois da liberação. Também é necessário definir o encerramento do cliente zlog e revisar a limpeza nos caminhos de erro do probe. A atualização de firmware contém operações de apagamento e gravação da memória do controlador LED. Ainda precisamos verificar quando essas operações são acionadas e como impedir gravações não autorizadas durante um ensaio.

O candidato foi assinado localmente com um certificado autoassinado Coding-BR. A assinatura CMS foi verificada com o certificado público. A confiança pelo kernel não foi demonstrada. A chave privada fica fora do repositório em `~/.local/share/nx809j/keys/zte_led/`. Nenhum módulo foi enviado ao aparelho nesta revisão.

## English

**Status: experimental candidate, not installed or tested on the device.** This module controls the Awinic AW22XXX RGB LED over I²C. The review uses the existing candidate source and the collected original module. The dashboard reports the observed device state separately.

The ARM64 build completed. All 62 original imported symbols match the CRCs in the diagnostic table used for the build. The candidate adds `scnprintf` and neither module exports symbols. The table includes an experimental bridge for zlog symbols. The complete vendor symbol table and `vmlinux` are unavailable. The compiler and `vermagic` differ from stock. These results do not establish kernel acceptance.

The LED host tests passed with ASan and UBSan. The project suite had 14 passes and `zte_tpd` still has no harness. Firmware header length, checksum and payload bounds are now checked before copying. The sysfs parameter output respects the buffer size. Tests include truncated input, oversized payloads and invalid checksums.

### Before device testing

Removal currently does not cancel the timer, drain work or synchronize `request_firmware_nowait` callbacks. They may access freed state. The zlog client lifetime and probe error cleanup also need review. The firmware update path can erase and program the LED controller's memory. Its triggers and a way to prevent unauthorized writes during testing still need verification.

The candidate was signed locally with a self-signed Coding-BR certificate. CMS verification succeeded with the public certificate. Kernel trust has not been demonstrated. The private key remains outside the repository at `~/.local/share/nx809j/keys/zte_led/`. No module was sent to the device during this review.

## Repetir / Reproduce

~~~sh
mkdir -p .build
gcc -std=gnu11 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer \
  drivers/zte_led/tests/host_test.c -o .build/zte-led-sanitized
UBSAN_OPTIONS=halt_on_error=1 .build/zte-led-sanitized
python3 tests/run_host.py
~~~

For an ARM64 build, provide a prepared kernel source and output, the diagnostic symbol table including the zlog bridge, and the original module. The build script only writes to a new local directory.

~~~sh
KERNEL_SOURCE=/path/to/kernel KERNEL_OUT=/path/to/output \
SYMVERS=/path/to/diagnostic.symvers STOCK=/path/to/zte_led.ko \
OUT=/tmp/zte-led-review-new tools/build_zte_led_review.sh
~~~
