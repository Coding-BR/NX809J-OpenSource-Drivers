# soc_fan · Regulador e ensaio preparado / Regulator and prepared trial

## Português

O driver controla a ventoinha por PWM, GPIO, interrupções e regulador. O original está ativo e vinculado à plataforma `soc,fan` no NX809J. A leitura registrou `fan_enable=0` e nível salvo 2. A leitura de contagem de velocidade foi evitada porque o callback pode tentar reiniciar a ventoinha. [Estado anterior](../validation/soc-fan-device-baseline.json).

A candidata agora mantém a referência de regulador adquirida pelo próprio consumidor. O nível só é aplicado após a habilitação bem-sucedida. Ao desligar, libera apenas a referência própria. Falhas de PWM tentam liberar a referência recém-adquirida. Uma falha na liberação mantém o registro para nova tentativa. A escrita direta de PWM continua com o comportamento anterior e exige validação física.

A revisão dos testes revelou que o destino simulado de PWM não estava ligado ao gancho de emulação anterior. O gancho foi corrigido. A comparação atual cobre 768 cenários sem regulador e com PWM bem-sucedido, usando `usage_power=0`. Outros 32 casos verificam referências, trilho compartilhado e falhas na candidata. Foram repetidos 228 casos de inicialização e ciclo de vida, com diferenças deliberadas registradas. O teste de comparação exclui a política de regulador compartilhado, coberta pelo teste dedicado.

Duas compilações limpas coincidem. Dos 41 CRCs de importação originais, 40 estão presentes e coincidem. O log `_printk` foi omitido. Há cinco importações adicionais para limpeza. Os 12 prefixos KCFI coincidem. O runtime difere do original.

**A candidata está ativa após reinstalação autorizada.** O primeiro ensaio confirmou boot e vínculo. Como o usuário inicialmente não percebeu rotação, o par anterior foi restaurado pelo TWRP e conferido. Na reinstalação, o usuário confirmou que a ventoinha girava com o nível 2 habilitado. O sistema confirmou identidade Coding-BR, vínculo e hashes das partições. A rotação foi informada pelo usuário. RPM, desempenho térmico, concorrência e suspensão permanecem sem medição. [Resultado](../validation/soc-fan-device-trial.json).

## English

The driver controls the fan through PWM, GPIO, interrupts and a regulator. Stock is live and bound to the `soc,fan` platform device. Read-only collection observed `fan_enable=0` and saved level 2. The speed-count attribute was avoided because its callback can attempt a fan reset. [Baseline](../validation/soc-fan-device-baseline.json).

The candidate tracks its own regulator reference. It enables the supply before applying a level and releases only its own reference on shutdown. A failed PWM application attempts to release a newly acquired reference. Failed release retains ownership for a later retry. Direct PWM writes retain their previous behavior and need physical validation.

Review found that the previous emulation did not hook the simulated PWM target. The hook was corrected. The current comparison covers 768 cases without a regulator, with successful PWM and `usage_power=0`. Another 32 cases check candidate reference ownership, shared rails and failures. The 228 probe and lifecycle cases were repeated with intentional differences recorded. Shared-supply policy is covered by the dedicated test.

Two clean builds match. Forty of 41 stock import CRCs match. `_printk` was omitted. Five additional imports support cleanup. All 12 KCFI prefixes match. Runtime differs from stock.

**The candidate is active after an authorized reinstall.** The first trial passed boot and binding. The user initially did not perceive rotation, so the previous pair was restored and verified through TWRP. After reinstalling, the user confirmed rotation at enabled level 2. Coding-BR identity, binding and partition hashes matched. RPM, cooling performance, concurrency and suspend remain unmeasured. [Result](../validation/soc-fan-device-trial.json).

## Evidências / Evidence

[Assinatura](../validation/soc-fan-signed-owned.json) · [Imagens](../validation/soc-fan-image-preflight.json) · [Controle](../validation/soc-fan-owned-emulation.json) · [Inicialização](../validation/soc-fan-owned-probe-emulation.json) · [Regulador](../validation/soc-fan-owned-supply-ownership.json) · [CRCs](../validation/soc-fan-owned-versions.json) · [KCFI](../validation/soc-fan-owned-kcfi.json) · [Runtime](../validation/soc-fan-owned-runtime.json) · [Reprodução](../validation/soc-fan-owned-reproducibility.json) · [Preparação](../tools/prepare_soc_fan_trial_image.py) · [Gravação](../tools/write_soc_fan_trial.sh) · [Restauração](../tools/restore_soc_fan_trial.sh) · [Leitura](../tools/probe_soc_fan_device.py)
