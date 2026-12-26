# zte_stats_info · Equivalência e testes / Equivalence and tests

[Resultados / Results](../validation/zte-stats-info-equivalence.json) · [Instalação / Deployment](zte-stats-info-deployment.md) · [Fonte / Source](../drivers/zte_stats_info/)

## Português

**O substituto Coding-BR funciona nos caminhos testados no NX809J. A equivalência de 100% não foi demonstrada.** O teste no aparelho usou o módulo já ativo, sem gravar partições.

### Evidências

- O teste Generic Netlink executou 12 rodadas com o processo e três threads. Verificou identidade por PID, versão e tamanho da resposta, monotonicidade dos contadores e limites inferiores da agregação por TGID.
- PID e TGID inexistentes retornaram `ESRCH`. Uma máscara inválida retornou `EINVAL`. O registro e a remoção de um ouvinte da CPU 0 passaram no mesmo socket. Ao final, o módulo estava `live` com referência zero.
- O original havia respondido às consultas básicas PID/TGID antes da troca. O teste de múltiplas threads não foi executado no original nas mesmas condições.
- A comparação dos arquivos ARM64 incluiu oito funções. Em `zte_mk_reply`, `zte_cgroupstats_user_cmd` e `__zte_lock_task_sighand`, bytes e registros de relocação coincidiram. Outras funções apresentam diferenças de relocação ou instruções. Em `zte_taskstats_user_cmd`, 471 de 473 instruções coincidiram após normalizar chamadas diretas a funções nomeadas. Isso é uma medida estrutural e não prova equivalência semântica.
- A emulação de `zte_parse` comparou 2.029 casos com oito CPUs, incluindo entradas inválidas e falhas de alocação modeladas. Os resultados, os 64 bits da primeira palavra da máscara e a sequência de auxiliares coincidiram nesses casos. Os auxiliares do kernel foram simulados.

### Diferença conhecida e limites

Em uma configuração simulada com 64 CPUs, a entrada `32` retornou 0 no original e `-ERANGE` no substituto. O substituto limita a leitura a 32 CPUs para evitar escrita além da variável local. A interface de ouvintes usa os 32 bits inferiores. Essa diferença impede afirmar equivalência integral.

Não foram comprovados todos os campos, caminhos de concorrência, notificações de saída de tarefas, condições de pressão de memória ou comportamento em outras configurações de kernel. Os 45 CRCs de versões de símbolos coincidem com o original. A tabela de símbolos usada na compilação é diagnóstica, e a coincidência não garante ABI integral.

### Repetição

Os arquivos originais e o módulo assinado são mantidos localmente. Na raiz do projeto, forneça os caminhos desses arquivos em `STOCK` e `SIGNED`.

~~~sh
python3 -m pip install --target .build/equivalence-deps unicorn==2.1.4 pyelftools==0.33
PYTHONPATH=.build/equivalence-deps python3 tools/verify_stats_binary.py \
  --stock "$STOCK" --candidate "$SIGNED" --cases 1000
~~~

Para o teste no aparelho, compile `tools/zte_stats_runtime_test.c` com o compilador ARM64 do Android NDK e execute o binário temporário por ADB com acesso root. O teste consulta apenas suas próprias threads e registra e remove um ouvinte temporário. Remova o binário depois.

## English

**The Coding-BR replacement works on the tested NX809J paths. Full equivalence remains unproven.** The device test ran against the already active module without partition writes.

Twelve rounds covered the process and three worker threads, PID/TGID responses, monotonic counters and group aggregation bounds. Missing IDs returned `ESRCH`, an invalid mask returned `EINVAL`, and a CPU 0 listener was registered and removed. The module remained live with zero references. The stock module passed the earlier basic PID/TGID queries, but did not undergo the same multithreaded test.

Eight ARM64 functions were compared statically. Three had identical bytes and relocation records. For `zte_taskstats_user_cmd`, 471 of 473 instructions matched after normalizing direct calls to named functions. Structural matches do not prove semantics. Emulated `zte_parse` matched in 2,029 cases with eight CPUs using modeled kernel helpers.

With 64 simulated CPUs, input `32` returned 0 on stock and `-ERANGE` on the replacement. The replacement caps parsing at 32 CPUs to prevent writing beyond the local variable. Full ABI, concurrency, task exit notifications and memory pressure behavior remain unverified. All 45 symbol-version CRCs matched, with the diagnostic build symbol-table limitations described in the candidate audit.

The commands above reproduce the offline comparison with local artifacts. Compile the runtime test with the Android NDK ARM64 compiler and run it temporarily through rooted ADB. It queries its own threads and cleans up its listener. Remove the temporary binary afterward.
