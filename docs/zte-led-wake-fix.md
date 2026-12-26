# zte_led · Inicialização do controlador / Controller startup

**Ensaio posterior instalado e ativo / Later trial installed and live** · [Resultado / Result](zte-led-deployment-v2.md)

[Registro / Record](../validation/zte-led-wake-fix.json) · [Ensaio anterior / Previous trial](zte-led-deployment.md)

## Português

**Correção local, validada em simulação e preparada em imagens assinadas.** O usuário confirmou que a luz voltou a funcionar com o driver anterior. A instalação posterior está registrada no relatório v2.

Na desmontagem do módulo original, o probe deixa o GPIO de reset em nível baixo após iniciar o temporizador de um segundo. O helper de escrita eleva o GPIO após duas falhas e o callback original continua. No candidato anterior, o mesmo erro na primeira escrita interrompia a pré-verificação do firmware. O estado de atualização passava a 3 e os caminhos de configuração RGB eram bloqueados. Isso corresponde aos erros vistos no ensaio.

A correção verifica o nível do GPIO antes da pré-verificação, eleva a saída quando está baixa e aguarda 1 a 1,5 ms. Se a operação falhar, interrompe a sequência. A política de bloqueio de gravação de flash permanece ativa por padrão.

O teste simula um barramento que só responde com o GPIO alto. O código anterior falhou nesse cenário e o corrigido passou. Também foi testada a falha ao elevar o GPIO, sem acesso ao barramento ou apagamento de flash. Os testes de host e a compilação ARM64 passaram.

A causa no aparelho ainda precisa ser confirmada. O ensaio anterior não registrou diretamente o nível do GPIO nem a primeira transação. Diferenças de temporização, firmware e outros caminhos ainda podem afetar o resultado. A compilação usa uma tabela diagnóstica de símbolos e emite aviso sobre a ausência de Module.symvers do kernel base.

## English

**Local fix validated in simulation and prepared as signed images.** The user confirmed the light works with the previous driver. The later installation is recorded in the v2 report.

The stock probe leaves the reset GPIO low after starting the one-second timer. Its write helper raises the GPIO after two failures and the original callback continues. The previous candidate aborted firmware precheck on the failed first write. Update state became 3 and RGB configuration paths were blocked. This matches the trial errors.

The fix checks the GPIO level before precheck, raises the output if low and waits 1 to 1.5 ms. A GPIO failure stops the sequence. Flash programming remains disabled by default.

The host test models a bus that responds only when reset is high. The previous code failed and the fixed code passed. A GPIO failure test also confirms no bus access or flash erase. Host tests and the ARM64 build passed.

The physical cause remains unconfirmed. The trial did not directly capture the GPIO level or first transaction. Timing, firmware and other paths may still affect the result. The build uses a diagnostic symbol table and warns that the base kernel Module.symvers is missing.

## Reproduzir / Reproduce

~~~sh
gcc -std=gnu11 -O1 -g -DZTE_LED_THREADED_TEST -pthread \
  -fsanitize=address,undefined -fno-omit-frame-pointer \
  drivers/zte_led/tests/host_test.c -o /tmp/zte-led-wake-test
UBSAN_OPTIONS=halt_on_error=1 /tmp/zte-led-wake-test
python3 tests/run_host.py
~~~

As imagens e a assinatura estão descritas em [preparação do ensaio](zte-led-wake-image.md). Os IDs da análise e os hashes estão no registro. A evidência completa do Ghidra e os binários permanecem locais. / Analysis IDs and hashes are in the record. Full Ghidra evidence and binaries remain local.
