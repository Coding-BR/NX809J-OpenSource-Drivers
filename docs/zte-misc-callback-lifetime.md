# zte_misc · Ciclo de vida dos callbacks / Callback lifetime

## Português

A comparação em ARM64 reproduziu quatro cenários no módulo original e no candidato `f05547ffc40483ffa7a853b324d40abb293dee84204ef01af13ae6cd5504606a`.

| Cenário | Resultado em ambos |
| --- | --- |
| Registro sequencial duplicado | O primeiro retorna 0 e o segundo retorna -14. |
| Dois registros intercalados antes da primeira escrita | Ambos retornam 0. |
| Leitura durante o preenchimento da tabela | O callback recebe argumento nulo antes de o argumento esperado ser gravado. |
| Proprietário retirado na simulação | A tabela ainda chama o endereço registrado. |

Os testes pausam instruções do binário em emulação e usam callbacks artificiais. Eles demonstram intercalamentos possíveis nesse modelo. Não medem a frequência, a ordenação entre CPUs ou o comportamento real de descarregamento no kernel. A retirada do proprietário é simulada sem liberar código ou memória.

A função original grava os campos da tabela separadamente. A interface exporta registro, leitura e estado de carregamento, sem operação de cancelamento de registro. A remoção de `zte_charger_policy` no binário original chama `devm_kfree` após remover o notificador e, quando aplicável, a fonte de vigília. Não foi encontrada chamada de cancelamento de registro do `zte_misc` nessa função. O contexto do consumidor pode ficar inválido se houver remoção enquanto os callbacks ainda estiverem registrados.

Na leitura do aparelho, `zte_misc` tinha três módulos dependentes e `zte_charger_policy` apresentava contagem de referências zero. As contagens são momentâneas e não comprovam que uma remoção seria permitida ou segura. Nenhum módulo foi removido.

### Próxima etapa

A reconstrução mantém o comportamento observado. Uma versão endurecida exigiria um contrato coordenado com os consumidores. Antes de qualquer ensaio físico, avaliar o seguinte desenho em uma variante separada.

1. Serializar o registro e publicar o conjunto de campos de forma consistente.
2. Acrescentar registro com proprietário explícito e cancelamento de registro associado à instância.
3. Impedir novas chamadas durante a remoção e aguardar as chamadas em andamento antes de liberar o contexto. SRCU pode atender callbacks que dormem, desde que o contexto de execução e a ordem de bloqueios sejam verificados.
4. Proteger a chamada ao módulo com `try_module_get` e `module_put` quando aplicável. Garantir a validade do ponteiro do proprietário antes de tentar obter a referência.
5. Testar registro concorrente, chamadas durante remoção, falhas de registro e repetição de associação. Avaliar compatibilidade dos consumidores originais antes de integrar a nova API.

Uma API adicional não protege automaticamente consumidores antigos. A retirada e liberação dos contextos precisam ser coordenadas com cada consumidor. A variante proposta ainda não foi implementada ou validada no kernel.

## English

The original and candidate matched in four synthetic ARM64 scenarios. Sequential duplicate registration returned 0 and -14. Two registrations interleaved before the first table write both returned 0. A reader could invoke the callback with a null argument during publication. A simulated retired owner left a callable pointer in the registry.

The emulator pauses instructions and uses artificial callbacks. It does not test actual module removal, CPU memory ordering or hardware. The original policy removal function calls `devm_kfree` and contains no observed zte_misc unregister call. A context can become stale if its owner is removed while the callback remains registered.

The device reported three holders of `zte_misc` and a zero reference count for `zte_charger_policy` at the time of inspection. These counts do not establish that removal is safe. No module was removed.

A hardened design remains a separate proposal. Serialize registration, publish a consistent descriptor, add an explicit owner and unregister operation, stop new calls and drain active calls before freeing the context. Evaluate SRCU for sleeping callbacks and module references with a valid owner lifetime. Migrate consumers and test teardown before integrating. Legacy consumers do not automatically gain these guarantees.

## Evidências / Evidence

- [Resultados da emulação / Emulation results](../validation/zte-misc-current-lifetime.json)
- [Observação do binário e aparelho / Binary and device observation](../validation/zte-misc-lifetime-observation.json)
- [Linux kernel module references](https://docs.kernel.org/6.9/driver-api/basics.html)
- [RCU review checklist](https://docs.kernel.org/next/RCU/checklist.html)

~~~sh
/tmp/zte-misc-venv/bin/python tools/test_zte_misc_lifetime_arm64.py \
  --stock "$STOCK" --candidate "$CANDIDATE"
~~~
