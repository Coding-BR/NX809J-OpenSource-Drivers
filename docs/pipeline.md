# Pipeline de reconstrução e validação

[Voltar ao painel do projeto](../README.md#painel-do-projeto)

## Português

A meta é compatibilidade demonstrável com o NX809J, Android 16 e kernel 6.12.23. O inventário cobre 305 arquivos em `vendor_dlkm` e 103 em `system_dlkm`. A lista não inclui todos os módulos de boot. Consulte o [inventário](../inventory/pt.md) antes de escolher um alvo.

| Etapa | Trabalho | Evidência para avançar |
|---|---|---|
| 1. Inventário | Identificar versão, slot, módulos, hashes e fontes disponíveis | Origem e hash do binário de referência |
| 2. Contrato | Comparar ELF, imports, exports, CRCs, layouts e dependências | Mapa de símbolos e divergências explicadas |
| 3. Reconstrução | Analisar funções no Ghidra e conferir assembly AArch64, erros e liberação | Fonte com proveniência e limites conhecidos |
| 4. Testes locais | Compilar e executar testes de lógica, limites e falhas | Logs reproduzíveis, incluindo falhas |
| 5. Build | Compilar com a configuração e toolchain correspondentes ao kernel | Artefatos, hashes, KMI e diferenças registradas |
| 6. Piloto | Planejar ensaio isolado com autorização específica e recuperação preparada | Leitura, ciclo de vida e limpeza verificados no aparelho |
| 7. Integração | Comparar com o original, medir efeitos reais e revisar dependências | Evidências por cenário e decisão explícita antes de substituir |

### Ferramentas

- ADB e root para observação do aparelho userdebug.
- Ghidra para análise estática de binários autorizados, ferramentas ELF para símbolos e relocação.
- Clang e o ambiente de build correspondente ao kernel para compilar.
- Testes de host, KUnit e rastreamento do kernel quando aplicáveis.
- Magisk para variantes de teste autorizadas. TWRP pode auxiliar na recuperação após verificar acesso e backups.

### Documentação contínua

Ao localizar uma nova fonte, atualize o registro de fontes com URL, revisão, licença, hash e caminho local. Após cada validação, atualize o relatório do driver, o [registro de drivers e fontes](driver-validation-log.md), o README e o painel visual. Registre separadamente boot, identidade e testes funcionais. Publique as evidências no GitHub.

### Rodada offline

A [rodada de reconstrução](offline-reconstruction-round.md) registra três candidatos locais e os builds descartados. A comparação de objetos nomeados e a emulação isolada complementam a análise de código. Nenhum desses resultados altera o estado físico do painel. A instalação continua sujeita a autorização específica.

### Ordem de trabalho

O candidato local atual é [ledtrig-pattern](ledtrig-pattern-reconstruction.md). Boot, identidade e registro do gatilho passaram no [ensaio físico](ledtrig-pattern-device-trial.md). Os padrões físicos continuam sem teste.

Começar por fornecedores compartilhados como `zlog_exception` e `zlog_common`, depois revisar clientes e dependências. IMEM e sensibilidade dos sensores já têm variantes ou testes específicos. Os demais candidatos continuam sujeitos à revisão individual. A compilação ou um teste simulado não certificam substituição do módulo original.

Preserve os arquivos originais e registre hashes, comandos e resultados em [validation](../validation/). Não carregue, remova ou substitua módulos sem autorização específica. Registre a estratégia de recuperação antes de qualquer ensaio no hardware.

## English

Record new source files with their URL, revision, license, hash and local path. After each validation, update the driver report, [source and validation log](driver-validation-log.md), README and dashboard. Record boot, identity and functional tests separately.

Inventory the device and available sources, recover the binary contract, reconstruct and review the code, run local tests, build against the matching kernel configuration, then validate an isolated pilot with specific authorization and a recovery plan. Record hashes, logs, ABI differences and hardware evidence separately. See the [inventory](../inventory/en.md) and [validation records](../validation/).
