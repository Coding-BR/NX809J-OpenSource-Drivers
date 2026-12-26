# zte_misc · Revisão local / Local review

[Registro / Record](../validation/zte-misc-review.json) · [Fonte / Source](../drivers/zte_misc/)

## Português

**Candidato local compilado. Instalação bloqueada pela diferença de ABI.** O original continua ativo no aparelho. O módulo fornece o registro de callbacks e parâmetros compartilhados usados por componentes de energia. A leitura do aparelho mostrou dependências de `qti_battery_charger`, `zlog_test` e `zte_charger_policy`.

A análise do módulo original identificou entradas de 40 bytes no registro e três funções exportadas. A compilação candidata manteve os 27 imports originais e adicionou três funções de suporte. A tabela de símbolos usada é diagnóstica e o kernel base não tem Module.symvers disponível.

Os CRCs de `zte_misc_get_node_val` e `zte_poweroff_charging_status` coincidem. O de `zte_misc_register_callback` difere, conforme o registro. A assinatura KCFI da função de registro agora coincide com a original após usar o tipo `struct zte_misc_ops *` sem `const`, seguido de `void *`. A declaração foi inferida por compilação e comparação dos prefixos KCFI. O CRC continua divergente. A duração dos callbacks e a concorrência permanecem sem validação no kernel.

Os testes locais cobrem registro, leitura, erros, limites de nomes, classificação de resistência simulada e ciclo de vida dos GPIOs. A limpeza dos nomes de GPIO foi corrigida e protegida por mutex. A origem real da resistência usada pelo getter de bateria continua sem confirmação. A simulação fornece um valor artificial.

A compilação ARM64, os testes com sanitizadores e a suíte local passaram. Nenhuma escrita foi feita no aparelho. O candidato permanece sem assinatura e sem instalação.

## English

**Local candidate built. Installation is blocked by an ABI difference.** The original remains active. This module provides a shared callback registry and parameters used by power components. Read-only device inspection showed holders `qti_battery_charger`, `zlog_test` and `zte_charger_policy`.

Stock analysis identified 40-byte registry entries and three exports. The candidate retained all 27 original imports and added three support functions. The symbol table is diagnostic and the base kernel Module.symvers is unavailable.

The CRCs of `zte_misc_get_node_val` and `zte_poweroff_charging_status` match. The CRC of `zte_misc_register_callback` differs. The registration function now has the same KCFI prefix as stock after using `struct zte_misc_ops *` without `const`, followed by `void *`. The declaration was inferred by compilation and KCFI prefix comparison. The CRC still differs. Callback lifetime and concurrency remain unverified in the kernel.

Local tests cover registration, reads, errors, name bounds, simulated resistance classification and GPIO lifecycle. GPIO label cleanup was fixed and protected by a mutex. The real source of battery resistance remains unconfirmed. The simulation supplies an artificial value.

The ARM64 build, sanitizer tests and local suite passed. No device writes were performed. The candidate remains unsigned and uninstalled.

## Emulação ARM64 e consumidores / ARM64 emulation and consumers

Cinco cenários foram executados com os binários original e candidato em emulação local. Os resultados coincidiram para registro inválido, registro repetido, leitura, escrita, valor privado alternativo, erro de callback, número inválido e callbacks ausentes. Os stubs simulam funções do kernel e callbacks. A emulação não executa o carregador de módulos, o kernel real ou testes físicos.

A inspeção dos descritores de 40 bytes dos consumidores encontrou os identificadores CFI esperados nos slots de escrita e leitura. Foram observados 6 e 7 callbacks em `zte_charger_policy`, 1 e 1 em `zlog_test`, e 1 e 2 em `qti_battery_charger`. A seleção usa nome e tamanho dos descritores. O resultado não verifica duração dos callbacks ou concorrência.

O gerador de versões considera privada a estrutura definida em `.c`. O candidato atual produz `0x61afab7e` e o original `0xfd820cec`. Um experimento anterior com o tipo `zte_misc_cb` em cabeçalho produziu `0x77b0f751`. A declaração completa usada para gerar o CRC original continua desconhecida.

Five scenarios ran against both ARM64 binaries in local emulation. Results matched for invalid and repeated registration, reads, writes, fallback private data, callback errors, invalid numbers and missing callbacks. Stubs simulate kernel functions and callbacks. The emulator does not run the module loader, the real kernel or physical tests.

Inspection of the consumers’ 40-byte descriptors found the expected CFI identifiers in the write and read slots. Counts were 6 and 7 in `zte_charger_policy`, 1 and 1 in `zlog_test`, and 1 and 2 in `qti_battery_charger`. Descriptor selection uses name and size. Callback lifetime and concurrency remain unverified.

The version generator treats structures defined in `.c` as private. The current candidate produces `0x61afab7e` and stock produces `0xfd820cec`. An earlier experiment with `zte_misc_cb` in a header produced `0x77b0f751`. The complete declaration used to generate the stock CRC remains unknown.

A emulação adicional carregou os módulos originais de `zlog_test` e `zte_charger_policy` junto de cada variante de `zte_misc`. Quatro cenários com valores 0 e 1 exercitaram os callbacks reais de leitura e escrita. A escrita manteve o valor existente para evitar ações externas. Os resultados coincidiram. A compilação local de `zte_charger_policy` também passou.

Additional emulation loaded the stock `zlog_test` and `zte_charger_policy` modules alongside each `zte_misc` variant. Four scenarios with values 0 and 1 exercised real read and write callbacks. Writes kept the existing value to avoid external actions. Results matched. The local `zte_charger_policy` build also passed.

[Prefixos das exportações / Export prefixes](../validation/zte-misc-export-kcfi.json) · [Callbacks reais / Real callbacks](../validation/zte-misc-real-consumers-arm64.json)

[Emulação / Emulation](../validation/zte-misc-arm64-emulation.json) · [CFI dos consumidores / Consumer CFI](../validation/zte-misc-consumer-cfi.json)

## Verificação do CRC com consumidores / Consumer CRC check

Os três módulos consumidores coletados solicitam `0xfd820cec` para `zte_misc_register_callback`. O candidato fornece `0x61afab7e`. A verificação local rejeita o candidato e aceita o original como controle. A análise segue a comparação de versões do código GKI de referência. O carregador do aparelho não foi executado.

Uma experiência com 64 combinações de qualificadores de ponteiros em cada uma de duas formas de declaração manteve o KCFI igual ao original em todos os casos. Nenhuma combinação reproduziu o CRC original com os nomes de parâmetros `callback` e `priv`. Os resultados mostram que a coincidência KCFI não determina a declaração completa. A definição original e os dados de build continuam necessários para confirmar a origem da diferença.

All three collected consumer modules request `0xfd820cec` for `zte_misc_register_callback`. The candidate supplies `0x61afab7e`. The local check rejects the candidate and accepts stock as a control. The comparison follows the reference GKI version check. The device loader was not run.

An experiment tested 64 top-level pointer qualifier combinations for each of two declaration forms. All matched the stock KCFI prefix. None matched the stock CRC with parameter names `callback` and `priv` held fixed. KCFI agreement does not establish the full declaration. The original definition and build information remain needed to confirm the cause of the difference.

[Versões dos consumidores / Consumer versions](../validation/zte-misc-dependency-versions.json) · [Experimento / Experiment](../validation/zte-misc-qualifier-probe.json)

## Sondagem root do aparelho / Root device probe

A ferramenta consultou o aparelho por ADB com root, somente para leitura. O `zte_misc` estava ativo e os três consumidores estavam listados como dependentes. O SHA-256 do arquivo em `vendor_dlkm` coincide com a referência local. O CRC de registro extraído desse arquivo é `0xfd820cec` e os três arquivos consumidores solicitam o mesmo valor.

A configuração ativa habilita GENDWARFKSYMS, MODVERSIONS, KCFI e BTF. Os quatro módulos coletados não contêm seções DWARF ou BTF. Só o BTF de `vmlinux` estava disponível em `/sys/kernel/btf` e não apresentou os nomes procurados. A sondagem não leu memória do kernel e não carregou módulos. Os CRCs vêm dos arquivos em disco.

Para identificar a causa exata, precisamos da declaração usada no build original e dos dados de versão gerados para `zte_misc_register_callback`. A melhor evidência é o `.symtypes` ou a expansão de `gendwarfksyms` do build correspondente ao aparelho. Um `zte_misc.ko` sem remoção de DWARF, junto com a versão da ferramenta e os headers desse build, também pode ajudar. O `Module.symvers` confirma o CRC esperado e não contém a declaração completa. O aparelho não forneceu esses dados nesta sondagem.

The probe used an authorized ADB root shell for read-only inspection. `zte_misc` was live and the three consumers were listed as holders. The `vendor_dlkm` file SHA-256 matches the local reference. The file exports CRC `0xfd820cec` for registration and all three consumer files request it.

The active configuration enables GENDWARFKSYMS, MODVERSIONS, KCFI and BTF. The four modules lack DWARF and BTF sections. Only `vmlinux` BTF was available under `/sys/kernel/btf` and it contained none of the searched names. The probe did not read kernel memory or load modules. CRCs came from on-disk files.

To determine the exact cause, we need the original build declaration and version data for `zte_misc_register_callback`. The matching build's `.symtypes` or expanded `gendwarfksyms` output is the most useful evidence. An unstripped `zte_misc.ko` with DWARF, the tool version and matching headers may also help. `Module.symvers` confirms the expected CRC and does not contain the full declaration. The device did not supply these data in this probe.

[Resultado da sondagem / Probe result](../validation/zte-misc-device-abi-probe.json)

~~~sh
python3 tools/probe_zte_misc_device_abi.py --adb /path/to/adb \
  --candidate /path/to/zte_misc-candidate.ko
~~~

Requer ADB root já autorizado, `modprobe` e `readelf` no computador. `bpftool` é usado quando disponível. / Requires an already authorized ADB root shell, host `modprobe` and `readelf`. `bpftool` is used when available.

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

Para repetir a emulação local / To repeat local emulation

~~~sh
python3 -m venv /tmp/zte-misc-venv
/tmp/zte-misc-venv/bin/pip install -r tools/requirements-zte-misc-emulation.txt
/tmp/zte-misc-venv/bin/python tools/test_zte_misc_arm64.py \
  --stock /path/to/zte_misc-stock.ko --candidate /path/to/zte_misc-candidate.ko
/tmp/zte-misc-venv/bin/python tools/check_zte_misc_consumers.py \
  /path/to/zte_charger_policy.ko /path/to/zlog_test.ko /path/to/qti_battery_charger.ko
~~~

~~~sh
/tmp/zte-misc-venv/bin/python tools/check_zte_misc_kcfi.py \
  --stock /path/to/zte_misc-stock.ko --candidate /path/to/zte_misc-candidate.ko
/tmp/zte-misc-venv/bin/python tools/test_zte_misc_consumers_arm64.py \
  --stock /path/to/zte_misc-stock.ko --candidate /path/to/zte_misc-candidate.ko \
  --zlog /path/to/zlog_test.ko --policy /path/to/zte_charger_policy.ko
~~~

~~~sh
/tmp/zte-misc-venv/bin/python tools/check_zte_misc_dependency_versions.py \
  --stock /path/to/zte_misc-stock.ko --candidate /path/to/zte_misc-candidate.ko \
  --consumer /path/to/zte_charger_policy.ko --consumer /path/to/zlog_test.ko \
  --consumer /path/to/qti_battery_charger.ko
/tmp/zte-misc-venv/bin/python tools/probe_zte_misc_qualifiers.py \
  --clang /path/to/clang --gendwarfksyms /path/to/gendwarfksyms \
  --stock /path/to/zte_misc-stock.ko
~~~

O primeiro comando retorna código 1 quando há divergência. / The first command exits with code 1 on a mismatch.
