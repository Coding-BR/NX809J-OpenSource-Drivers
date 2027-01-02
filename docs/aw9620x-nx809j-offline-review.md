# AW9620x no NX809J · revisão local

## Português

A candidata do sensor SAR capacitivo foi recompilada para ARM64. Duas compilações separadas, com a mesma árvore de kernel preparada, produziram o mesmo arquivo. Os 63 CRCs de importação coincidem com os do módulo original. Isso confirma a correspondência das importações e a repetibilidade desta compilação.

A equivalência completa continua pendente. A comparação estrita dos corpos de função aprovou 10 de 80 nomes na união e a comparação normalizada do módulo divergiu. Todos os nomes de função do original aparecem na candidata nesta compilação. A candidata acrescenta `aw9620x_check_nvr_chipid`. A presença de nomes não comprova equivalência. O sensor físico não foi testado e nenhum módulo foi instalado.

As correções locais cobrem a escrita mascarada, a seleção de endereço ISP, a sequência de abertura e fechamento APB e a recuperação do valor de ajuste. Foram revisados também os pontos de chamada de leitura dos checksums. A rotina de recuperação foi ligada aos caminhos de inicialização e atualização identificados no original. O fluxo de atualização agora distingue boot antigo, identificação NVR e tempo esgotado do IRQ.

## Testes e limites

| Rotina | Casos ARM64 simulados | Resultado |
| --- | ---: | --- |
| Transporte I²C | 224 | Mensagens e novas tentativas coincidem nos casos de sucesso e erro negativo. Mais 96 casos confirmam que a candidata repete ou rejeita transferências incompletas. |
| Escrita mascarada | 260 | Transações e retorno coincidem com leitura bem-sucedida. Três erros de leitura adicionais interrompem a escrita na candidata. |
| Leitura com acesso APB | 320 | Sequência, retorno e saída coincidem nos caminhos simulados. |
| Leitura ISP | 384 | Seleção do comando por endereço, retorno e saída coincidem. |
| Espera de conclusão ISP | 12 | Leituras, atrasos e retorno coincidem, incluindo limite e erro de leitura. |
| Diagnóstico de IRQ | 96 | Leituras, argumentos de log e retorno coincidem, incluindo falhas de transporte. |
| Espera de IRQ inicial | 12 | Leituras, intervalos de espera e retorno coincidem nos limites simulados. |
| Recuperação de ajuste | 342 | Transações coincidem. Em 38 casos de falha de escrita do ajuste, a candidata retorna erro após tentar fechar o acesso. |

São 1.650 comparações ARM64 com serviços simulados. O teste adicional da candidata validou 266 entradas de identificação NVR. Um teste de controle de fluxo em C no computador cobriu 24 cenários com serviços simulados. Os testes cobrem as rotinas indicadas e não comprovam funcionamento integral, sensores, atualização de firmware ou comportamento em suspensão. As diferenças deliberadas de tratamento de erro precisam de revisão na integração. O original aceita contagens I²C não negativas mesmo quando incompletas. A candidata exige a quantidade esperada de mensagens.

A identificação NVR usa leitura APB no endereço `0x4190` e aceita os três IDs observados no original. O controle de fluxo foi comparado com a lógica observada no original. Os demais caminhos de firmware, registro de dispositivo e remoção exigem validação própria.

## Fontes e evidências

- [Fonte GPL do NX769J, revisões e hashes](../references/nx809j-aw9620x-source-abi/sources.json)
- [Diferenças aplicadas à fonte](../references/nx809j-aw9620x-source-abi/port.patch) · [Busca e referências de revisão](../references/nx809j-aw9620x-source-abi/search-20261231.json)
- [Resumo atual da candidata](../validation/aw9620x-20261231-candidate.json) · [Índice de progresso](../inventory/offline-progress.csv)
- [Compilações e CRCs](../validation/aw9620x-nx809j-bits/build-comparison.json) · [Funções](../validation/aw9620x-nx809j-bits/functions.json) · [Runtime](../validation/aw9620x-nx809j-bits/runtime.json)
- Resultados individuais em [validation/aw9620x-nx809j-bits](../validation/aw9620x-nx809j-bits/). Os testes usam o módulo original extraído da coleta autorizada.

Os arquivos descompilados públicos foram usados como referência de leitura e conferidos com as instruções do módulo original. As buscas em árvores truncadas não comprovam ausência de outras fontes. O código-base continua sendo a fonte GPL identificada do NX769J.

## English

The ARM64 SAR sensor candidate builds reproducibly against the same prepared kernel output. Both module builds were byte-identical and all 63 import CRCs matched stock. Strict function comparison matched 10 of 80 names and normalized module comparison still differed. No module was installed and the physical sensor was not tested.

Nine routines were compared in 1,650 simulated ARM64 cases. The candidate retries incomplete I²C transfers and reports failure after exhausting retries. Another 96 cases cover short transfers. Masked writes, APB and ISP reads, ISP polling and trim recovery were revised. Three additional candidate-only read errors prevent writes. In 38 trim-write failure cases the candidate reports the failure after attempting to close access. The stock behavior differs there.

The candidate NVR gate was tested in 266 cases using address `0x4190` and the three stock IDs. A host C control-flow harness covered 24 scenarios. The remaining firmware, registration and removal paths still need review. The source and evidence links above identify the inputs and test results.

## Reproduzir / Reproduce

Prepare a saída Kbuild ARM64 e os provedores de símbolos conforme [a configuração](../references/nx809j-aw9620x-source-abi/diagnostic.json). O diagnóstico estrito pode encerrar com erro enquanto houver diferenças. Use o módulo gerado somente nos testes locais. / Prepare the ARM64 Kbuild output and symbol providers. Strict diagnosis may exit with an error while differences remain. Use the generated module for local tests only.

```sh
python3 tools/build_source_diagnostic.py --module aw9620x \
  --reference nx809j-aw9620x-source-abi --kernel-source /path/kernel-source \
  --kernel-out /path/prepared-kernel-out --stock /path/aw9620x.ko \
  --test-python /path/venv/bin/python3 --output /path/new-output
python3 tools/test_aw9620x_reg_read_all_val.py --stock /path/aw9620x.ko \
  --candidate /path/new-output/module/aw9620x.ko --output /path/read-all.json
```

Os testes de comparação seguem o mesmo formato com os scripts em `tools/test_aw9620x_*.py`. O teste `test_aw9620x_nvr_chipid.py` recebe somente `--candidate` e `--output`. O teste `test_aw9620x_update_flow.py` recebe `--output` e usa um compilador C local. Para comparar duas compilações locais, use `tools/compare_aw9620x_builds.py` com `--stock`, `--candidate`, `--repeat` e `--output`. / The comparison scripts use the same arguments. The NVR gate takes `--candidate` and `--output`. The host flow test takes `--output` and uses a local C compiler. The build comparison also accepts a second candidate with `--repeat`.

## Ciclo de entrada revisado · 01/01/2027 / Input lifecycle review

**Parcial. Não instalar.** O original e a candidata anterior apresentaram a mesma sequência de remoção em [1.024 casos ARM64 simulados](../validation/aw9620x-remove-arm64-20270101.json). A API do Linux orienta usar `input_unregister_device` após o registro e `input_free_device` antes do registro ou após falha de registro. A [revisão das fontes](../references/nx809j-aw9620x-source-abi/linux-input-lifecycle.json) identifica os arquivos locais e a documentação oficial.

A candidata foi ajustada para liberar um dispositivo não registrado quando o registro falha e desregistrar uma vez os dispositivos registrados. Os ponteiros são zerados durante a limpeza. A sequência difere deliberadamente do original. Os [1.024 casos ARM64](../validation/aw9620x-remove-lifecycle-arm64-20270101.json) conferem a nova ordem com serviços simulados. Outros [64 casos de desligamento](../validation/aw9620x-shutdown-lifecycle-arm64-20270101.json) coincidiram com o original. O [teste de ciclo de vida](../validation/aw9620x-input-lifecycle-host-20270101.json) cobriu 82.944 combinações de canais e falhas simuladas no computador.

Duas compilações produziram o mesmo ELF. Os [63 CRCs de importação coincidem](../validation/aw9620x-input-lifecycle-build-20270101.json). A comparação estrita ainda coincide em 9 de 81 nomes de funções e o runtime difere. O `vermagic` também difere. A [comparação BTF](../validation/aw9620x-input-lifecycle-structured-btf-20270101.json) encontrou 12 tipos compartilhados selecionados coincidentes e o [BTF dividido](../validation/aw9620x-input-lifecycle-btf-build-20270101.json) reproduziu localmente. Isso não comprova equivalência integral ou funcionamento físico. Nenhum módulo foi assinado ou instalado.

**English.** The previous candidate matched stock removal call order in simulation. The new candidate follows Linux input ownership rules and deliberately differs from stock on cleanup. Host ownership tests, ARM64 removal and shutdown tests, repeat builds and selected BTF comparisons passed within their stated scope. Code and vermagic still differ. No device installation occurred.

### Reprodução / Reproduction

Prepare the kernel and toolchain as above, then use new output directories for two builds. The strict diagnostic exits with status 1 while differences remain. The built module is for local testing only.

~~~sh
python3 tools/test_aw9620x_input_lifecycle.py --output "$NEW_HOST_REPORT"
"$TEST_PYTHON" tools/test_aw9620x_remove.py --lifecycle-fixed \
  --stock "$STOCK" --candidate "$CANDIDATE" --output "$NEW_REMOVE_REPORT"
"$TEST_PYTHON" tools/test_aw9620x_shutdown.py \
  --stock "$STOCK" --candidate "$CANDIDATE" --output "$NEW_SHUTDOWN_REPORT"
~~~

## Reset e identificação · 01/01/2027 / Reset and identification

**Parcial. Não instalar.** A abertura APB, a espera e o fechamento após o reset foram ajustados conforme a sequência do original. Na [comparação anterior](../validation/aw9620x-soft-reset-before-20270101.json), 192 de 192 cenários divergiam. Na [nova comparação](../validation/aw9620x-soft-reset-after-20270101.json), os 192 coincidem quanto a escritas I²C, esperas, endereço e retorno. O transporte simulado retorna sucesso ou erro conforme o contrato da função local. Logs e reset físico não foram verificados.

O [callback sysfs soft_rst](../validation/aw9620x-soft-reset-attribute-20270101.json) coincidiu em 72 casos de despacho e retorno com serviços simulados. A análise da entrada e o reset físico não foram executados.

A [identificação do chip](../validation/aw9620x-chipid-reset-build-20270101.json) coincidiu em 532 casos simulados. A [finalização](../validation/aw9620x-shutdown-reset-build-20270101.json) coincidiu em 64 casos. Os [1.024 casos de remoção](../validation/aw9620x-remove-reset-build-20270101.json) verificam a ordem corrigida de liberação segundo a API Linux, com divergência deliberada do original. O [teste de propriedade de entrada](../validation/aw9620x-input-lifecycle-reset-build-host-20270101.json) cobriu 82.944 combinações em C com serviços simulados.

As [duas compilações](../validation/aw9620x-soft-reset-build-20270101.json) produziram SHA-256 `6ed28599a31df872e58101a8fe60c882d17024b199ea8ade6fe18f3abfb89995`. Os 63 CRCs de importação coincidem. A comparação estrita de bytes e chamadas externas coincide em 9 de 81 nomes, o runtime normalizado difere e o `vermagic` difere. [Doze tipos BTF selecionados](../validation/aw9620x-soft-reset-structured-btf-20270101.json) coincidem e o [BTF dividido](../validation/aw9620x-soft-reset-btf-build-20270101.json) reproduziu localmente. Esses resultados não comprovam equivalência integral. Nenhuma assinatura ou instalação foi realizada.

**English.** The APB reset sequence was corrected. All 192 modeled reset cases now match, compared with 192 differences before the correction. Chip ID and shutdown matched in 532 and 64 simulated cases. Removal follows Linux ownership rules and intentionally differs from stock. Two builds match, all 63 import CRCs match and 12 selected BTF layouts match. Code and vermagic still differ. No module was signed or installed, and physical behavior remains untested.

~~~sh
"$TEST_PYTHON" tools/test_aw9620x_soft_reset.py \
  --stock "$STOCK" --candidate "$CANDIDATE" --output "$NEW_RESET_REPORT"
"$TEST_PYTHON" tools/test_aw9620x_chipid.py \
  --stock "$STOCK" --candidate "$CANDIDATE" --output "$NEW_CHIPID_REPORT"
~~~

## Retorno da atualização · 02/01/2027 / Firmware result

A rotina `aw9620x_update_firmware` do original devolve diretamente o resultado de `aw9620x_fw_update`. A candidata agora faz o mesmo e mantém a gravação da versão do binário. O caminho adicional de recuperação que existia nessa rotina foi removido. Outras rotinas de atualização continuam exigindo comparação própria.

Os [960 cenários ARM64](../validation/aw9620x-firmware-wrapper-20270102/mapped-wrapper.json) compararam argumentos, versão armazenada e retorno, com a atualização e os logs simulados. Duas [compilações com caminhos normalizados](../validation/aw9620x-firmware-wrapper-20270102/mapped-build-comparison.json) produziram o mesmo ELF. Os 63 CRCs de importação coincidem. Os 53 prefixos KCFI compartilhados coincidem na comparação realizada.

A [revisão completa](../validation/aw9620x-firmware-wrapper-20270102/mapped-summary.json) ainda encontra apenas 9 de 81 nomes com bytes e chamadas externas iguais, runtime divergente e `vermagic` diferente. A remoção segue regras de propriedade de entrada do Linux e difere deliberadamente do original. Nenhuma assinatura, instalação ou validação física ocorreu. Os relatórios anteriores identificam as versões anteriores pelos respectivos hashes.

The stock wrapper returns the result of `aw9620x_fw_update` directly. The candidate now does the same and stores the binary version. [960 simulated ARM64 cases](../validation/aw9620x-firmware-wrapper-20270102/mapped-wrapper.json) compared arguments, stored version and return. Two builds with normalized paths produced identical ELF files. All 63 import CRCs and the 53 shared KCFI prefixes match. The full runtime and vermagic still differ, and only 9 of 81 function names matched in the strict comparison. Input cleanup intentionally follows Linux ownership rules. No device installation or physical validation occurred.

Reproduce the wrapper test with the newly built candidate and the original module.

~~~sh
"$TEST_PYTHON" tools/test_aw9620x_update_firmware.py \
  --stock "$STOCK" --candidate "$CANDIDATE" --output "$NEW_REPORT"
~~~

### Decisão inicial de atualização / Initial update decision

[150 cenários ARM64](../validation/aw9620x-firmware-wrapper-20270102/gate.json) compararam a decisão de iniciar o protocolo, incluindo versões iguais, diferentes, atualização direta e falha de leitura. O teste para ao entrar no protocolo. A transferência, a gravação e a recuperação do firmware ainda precisam de comparação e validação física.

[150 ARM64 scenarios](../validation/aw9620x-firmware-wrapper-20270102/gate.json) compared the decision to enter the protocol, including equal and different versions, direct updates and read failures. The test stops at protocol entry. Firmware transfer, writing and recovery remain unverified.

## Parada do protocolo · 02/01/2027 / Protocol stop

O intervalo de espera na consulta da interrupção foi ajustado para 1.000–1.010 µs, como no original. A [comparação de parada](../validation/aw9620x-stop-poll-20270102/stop.json) cobriu 216 cenários ARM64. Em 198, as sequências e os retornos coincidiram. Nos outros 18, a leitura mascarada falhou. O original escreve zero nesse registrador e a candidata evita a escrita. Essa diferença deliberada protege contra usar um valor não lido. O restante da sequência de parada coincidiu nesses cenários.

As [duas compilações](../validation/aw9620x-stop-poll-20270102/build.json) coincidiram com caminhos normalizados. A [revisão atual](../validation/aw9620x-stop-poll-20270102/summary.json) continua parcial, com 63 CRCs de importação coincidentes, runtime e `vermagic` divergentes. A candidata não foi instalada. Os testes não executaram firmware nem verificaram hardware.

Interrupt polling now waits 1,000–1,010 µs as observed in stock. The [stop comparison](../validation/aw9620x-stop-poll-20270102/stop.json) covered 216 ARM64 scenarios. 198 matched. In 18 failed masked reads, stock writes zero and the candidate skips the write. The remaining stop sequence matched in those cases. This intentional guard avoids writing an unread value.

[Two builds](../validation/aw9620x-stop-poll-20270102/build.json) matched with normalized paths. The [current review](../validation/aw9620x-stop-poll-20270102/summary.json) remains partial, with 63 matching import CRCs and differences in runtime and vermagic. No firmware or hardware operation was performed, and the candidate was not installed.
