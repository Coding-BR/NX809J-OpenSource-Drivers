# zte_misc · Revisão local / Local review

[Registro / Record](../validation/zte-misc-review.json) · [Fonte / Source](../drivers/zte_misc/)

## Português

**Candidato local compilado. Instalação bloqueada pela diferença de ABI.** O original continua ativo no aparelho. O módulo fornece o registro de callbacks e parâmetros compartilhados usados por componentes de energia. A leitura do aparelho mostrou dependências de `qti_battery_charger`, `zlog_test` e `zte_charger_policy`.

A análise do módulo original identificou entradas de 40 bytes no registro e três funções exportadas. A compilação candidata manteve os 27 imports originais e adicionou três funções de suporte. A tabela de símbolos usada é diagnóstica e o kernel base não tem Module.symvers disponível.

Os CRCs de `zte_misc_get_node_val` e `zte_poweroff_charging_status` coincidem. O de `zte_misc_register_callback` difere, conforme o registro. Ainda precisamos recuperar a declaração original e verificar a compatibilidade com os consumidores, inclusive CFI e duração dos callbacks. O CRC sozinho não comprova compatibilidade.

Os testes locais cobrem registro, leitura, erros, limites de nomes, classificação de resistência simulada e ciclo de vida dos GPIOs. A limpeza dos nomes de GPIO foi corrigida e protegida por mutex. A origem real da resistência usada pelo getter de bateria continua sem confirmação. A simulação fornece um valor artificial.

A compilação ARM64, os testes com sanitizadores e a suíte local passaram. Nenhuma escrita foi feita no aparelho. O candidato permanece sem assinatura e sem instalação.

## English

**Local candidate built. Installation is blocked by an ABI difference.** The original remains active. This module provides a shared callback registry and parameters used by power components. Read-only device inspection showed holders `qti_battery_charger`, `zlog_test` and `zte_charger_policy`.

Stock analysis identified 40-byte registry entries and three exports. The candidate retained all 27 original imports and added three support functions. The symbol table is diagnostic and the base kernel Module.symvers is unavailable.

The CRCs of `zte_misc_get_node_val` and `zte_poweroff_charging_status` match. The CRC of `zte_misc_register_callback` differs. The original declaration, consumer compatibility, CFI and callback lifetime still need investigation. A CRC alone cannot prove compatibility.

Local tests cover registration, reads, errors, name bounds, simulated resistance classification and GPIO lifecycle. GPIO label cleanup was fixed and protected by a mutex. The real source of battery resistance remains unconfirmed. The simulation supplies an artificial value.

The ARM64 build, sanitizer tests and local suite passed. No device writes were performed. The candidate remains unsigned and uninstalled.

## Reproduzir / Reproduce

~~~sh
KERNEL_SOURCE=/path/to/kernel KERNEL_OUT=/path/to/build \
SYMVERS=/path/to/diagnostic.symvers STOCK=/path/to/zte_misc.ko \
OUT=/tmp/zte-misc-review-new tools/build_zte_misc_review.sh

gcc -std=gnu11 -O1 -g -fsanitize=address,undefined \
  -fno-omit-frame-pointer drivers/zte_misc/tests/host_test.c -o /tmp/zte-misc-test
UBSAN_OPTIONS=halt_on_error=1 /tmp/zte-misc-test
python3 tests/run_host.py
~~~

Os binários e a evidência completa permanecem locais. / Binaries and full analysis evidence remain local.
