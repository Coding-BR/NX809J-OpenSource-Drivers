# zlog_common · Revisão do candidato / Candidate review

> **Atualização / Update** · O substituto está ativo e passou pela sonda funcional. / The replacement is live and passed the smoke test. [Resultado atual / Current result](zlog-common-deployment.md). As notas abaixo registram a etapa anterior. / The notes below describe the earlier stage.

> Revisão posterior disponível em [ponte experimental de ABI](zlog-common-abi-bridge.md). / See the [experimental ABI bridge](zlog-common-abi-bridge.md) for the subsequent review.

[Evidências / Evidence](../validation/zlog-common-review.json) · [Fonte / Source](../drivers/zlog_common/)

## Português

**Estado atual** · Candidato ARM64 compilado e testado no computador. A substituição no NX809J permanece bloqueada pela divergência dos cinco CRCs de exportação. O original continua ativo.

O módulo fornece registro de clientes, montagem de eventos e o dispositivo `/dev/zlog_comm`. Ele usa `zlog_write_internal` do `zlog_exception`. Na coleta somente leitura, sete módulos apareciam como dependentes ativos, incluindo `zte_led`, `zte_tpd` e `fp_goodix`.

### Revisão e testes

- A análise ARM64 do original examinou registro, liberação, gravação de conteúdo, notificação e processamento de eventos.
- O candidato agora serializa registro e liberação, trata nomes opcionais ausentes e impede a liberação repetida do buffer. O processamento mantém o bloqueio do cliente durante a montagem do evento.
- A inicialização informa falha se a fila de trabalho ou o dispositivo de controle não puder ser criado. Essas proteções alteram os caminhos de erro em relação ao original observado.
- Os testes locais passaram com AddressSanitizer e UndefinedBehaviorSanitizer. O teste de registro executou 16.000 ciclos em oito threads, também com os sanitizadores.
- A compilação ARM64 usou a configuração disponível e uma tabela diagnóstica de símbolos. Os 32 CRCs importados compartilhados coincidiram. O candidato acrescenta `destroy_workqueue`. A dependência declarada inclui `zlog_exception`.

### Bloqueio de compatibilidade

Os cinco CRCs exportados diferem do original. Os valores completos estão no registro de evidências. A opção de geração estável de versões também não eliminou a diferença. O cabeçalho reconstruído contém tipos e campos inferidos, e ainda não há comprovação da ABI de todos os consumidores.

O build não dispõe do `Module.symvers` completo do fabricante nem de `vmlinux` para BTF. Nenhum CRC foi forçado para simular compatibilidade. O candidato não foi assinado, instalado ou carregado no aparelho.

A próxima etapa é revisar os tipos e protótipos usados pelos consumidores ativos, comparar os acessos aos campos com o original e resolver a compatibilidade das exportações antes de planejar um ensaio no aparelho. Os testes de concorrência de registro não cobrem todos os callbacks ou a execução real do kernel.

### Repetir os testes locais

Na raiz do projeto

~~~sh
mkdir -p .build/zlog-common-review
gcc -std=gnu11 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer \
  drivers/zlog_common/tests/host_test.c -o .build/zlog-common-review/host-sanitized
UBSAN_OPTIONS=halt_on_error=1 .build/zlog-common-review/host-sanitized
gcc -std=gnu11 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer -pthread \
  drivers/zlog_common/tests/thread_test.c -o .build/zlog-common-review/thread-sanitized
UBSAN_OPTIONS=halt_on_error=1 .build/zlog-common-review/thread-sanitized
python3 tools/compare_module_versions.py --stock "$STOCK" --candidate "$CANDIDATE"
~~~

A última etapa exige os caminhos locais dos dois arquivos ELF e a ferramenta `modprobe`. O relatório compara versões de símbolos, sem certificar equivalência funcional.

## English

**Status** · The ARM64 candidate builds and passes host tests. All five exported symbol CRCs differ from stock, so device replacement remains blocked. The stock module is live.

The module supplies client registration, event formatting and `/dev/zlog_comm`, and imports `zlog_write_internal` from `zlog_exception`. Seven live holders were observed. The review added registry serialization, optional-name handling, lifecycle guards, locking during event construction and initialization failure cleanup. These changes intentionally affect some error paths.

Host tests and address/undefined sanitizers passed, including 16,000 registration cycles across eight threads. All 32 shared import CRCs matched using a diagnostic symbol table. The candidate adds `destroy_workqueue` and declares the `zlog_exception` dependency. The build lacks the complete vendor symbol table and BTF. No export CRCs were overridden.

The next work is to review consumer types and field accesses and resolve the export ABI. No candidate was signed, loaded or installed. The host concurrency test does not establish kernel scheduling or callback correctness. The commands above repeat the host tests and version comparison.
