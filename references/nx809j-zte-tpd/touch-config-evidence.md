# zte_tpd · Touch configuration evidence

## Português

A referência é o módulo ARM64 original do NX809J, SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`, Build ID `f8e6483a2e460be24278b63879be79b55d308d9d`. O binário permanece local. A licença de redistribuição do fabricante não foi estabelecida.

O código ARM64 e suas relocações orientaram a reconstrução de `syna_tcm_preserve_touch_report_config`. Os testes em Unicorn comparam contadores, buffers, chamadas e bloqueios com serviços simulados. Os logs não entram na comparação. A candidata rejeita dados truncados e buffers inconsistentes. Na falha de alocação, libera também o bloqueio do destino, que permanece ativo no original. Não houve teste físico.

## English

The reference is the original NX809J ARM64 module, SHA-256 `a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342`, Build ID `f8e6483a2e460be24278b63879be79b55d308d9d`. The binary remains local. The vendor redistribution license has not been established.

ARM64 code and relocations guided reconstruction of `syna_tcm_preserve_touch_report_config`. Unicorn tests compare counters, buffers, calls and locks with mocked services. Logs are excluded. The candidate rejects truncated data and inconsistent buffers. On allocation failure it also releases the destination lock, which remains held in stock. No physical test was performed.
