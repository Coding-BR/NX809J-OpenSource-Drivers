# zlog_common · Emulação do ciclo de vida / Lifecycle emulation

> **Atualização / Update** · O substituto está ativo e passou pela sonda funcional. / The replacement is live and passed the smoke test. [Resultado atual / Current result](zlog-common-deployment.md). As notas abaixo registram a etapa anterior. / The notes below describe the earlier stage.

[Resultados / Results](../validation/zlog-common-lifecycle-emulation.json) · [Emulador / Emulator](../tools/emulate_zlog_lifecycle.py) · [Ponte de ABI / ABI bridge](zlog-common-abi-bridge.md)

## Português

**A equivalência completa permanece sem comprovação.** A comparação executou caminhos selecionados dos binários ARM64 original e reconstruído em um emulador de CPU, com funções do kernel simuladas. Nenhum módulo foi instalado ou carregado no smartphone nesta etapa.

Foram comparados 31 cenários de registro, remoção, reinicialização, notificação e gravação. Em 23, os resultados observáveis coincidiram após a normalização descrita abaixo. Em oito, houve diferenças previstas de proteção.

- Para a remoção de um cliente ativo, o original mantém o ponteiro liberado e o candidato o limpa. A comparação verifica essa diferença e normaliza somente esse campo.
- Em quatro cenários, o candidato ignora um cliente já liberado. O original ainda executa a operação.
- Em quatro cenários, o original acessa um ponteiro inválido no modelo e o candidato retorna sem esse acesso. São dois casos de buffer ausente, um de remoção com cliente nulo e um de registro duplicado com nomes opcionais ausentes.

Os resultados incluem o estado do cliente, o buffer, o retorno quando aplicável e as chamadas modeladas. O relatório identifica os dois arquivos por SHA-256. A comparação usa o candidato com a ponte de metadados descrita no guia de ABI.

### Limites e reprodução

O emulador modela memória, bloqueios, alocação, filas e algumas funções auxiliares. A formatação cobre strings literais, incluindo erro e truncamento simulados. A autenticação de ponteiros é ignorada e SP_EL0 é simulado. Não há execução de callbacks reais, escalonamento concorrente do kernel, hardware ou validação de todos os caminhos. A ausência de diferenças em um cenário não garante equivalência fora dele.

Com Python, Unicorn 2.1.4 e pyelftools 0.33 disponíveis, execute na raiz do repositório. Informe os arquivos locais correspondentes aos hashes do relatório.

~~~sh
python3 -m pip install --target .build/equivalence-deps unicorn==2.1.4 pyelftools==0.33
export PYTHONPATH="$PWD/.build/equivalence-deps"
python3 tools/emulate_zlog_lifecycle.py \
  --stock /caminho/para/zlog_common-original.ko \
  --candidate /caminho/para/zlog_common-ponte.ko
~~~

Um teste no kernel real exige planejamento de recuperação e autorização específica para substituir o módulo. O original não oferece saída e tem sete dependentes ativos. Não tente removê-lo com `rmmod` nem carregar outro módulo com os mesmos símbolos exportados em paralelo.

## English

**Full equivalence remains unproven.** Selected ARM64 paths in the stock and reconstructed binaries were executed in a CPU emulator with modeled kernel helpers. No module was installed or loaded on the phone in this step.

The 31 registration, removal, reset, notification and record scenarios produced 23 matches after normalization and eight expected safety differences. On active removal, the candidate clears the freed pointer while stock retains it. The comparison checks and normalizes only that field. Four cases show the candidate ignoring a released client. Four invalid-pointer cases fault in the stock model and return safely in the candidate.

The report records file hashes. The model covers selected memory, lock, allocation, queue and helper behavior. Formatting uses literal strings, including simulated errors and truncation. Pointer authentication is skipped and SP_EL0 is modeled. Real callbacks, kernel scheduling, hardware and all possible paths remain untested.

The command above reproduces the comparison with the matching local binaries. Real-kernel replacement requires a verified recovery plan and specific authorization. The stock module has no exit routine and has seven active holders.
