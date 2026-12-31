# AWP1921 · revisão do trabalho periódico / Periodic worker review

## Português

O ELF original chama `enableMicroPump` dentro de `awp1921_check_handle` quando o estado indica recuperação. Essa função chama `cancel_delayed_work_sync` sobre o próprio `check_work`. A espera pode impedir a conclusão do callback que a iniciou. A [documentação de workqueues do Linux 6.12](https://docs.kernel.org/6.12/core-api/workqueue.html) descreve a espera síncrona. O risco foi identificado por análise estática e simulação, sem reproduzir uma falha no aparelho.

A [variante local](../variants/awp1921-worker-review/) separa a aplicação da configuração da bomba da espera síncrona. Chamadores externos ainda cancelam o trabalho. O callback evita aguardar a si próprio e mantém o reagendamento. Os nomes nos diagnósticos foram preservados.

| Verificação | Resultado |
|---|---|
| Arquitetura e compilação | ARM64, dois builds idênticos |
| CRCs de importação | 35/35 iguais ao original, incluindo `module_layout` |
| Origem dos CRCs | 34 exportações geradas de objetos de fontes conferidas, mais `module_layout` do conjunto anterior |
| KCFI e metadados | 14/14 etiquetas conferidas, nome, licença, dependências, alias e vermagic iguais |
| Comparação de bytes | Funções e runtime normalizado ainda divergem |
| Emulação ARM64 | 1.064 cenários, zero diferenças inexplicadas nos campos comparados, 10 diferenças de segurança anteriores e 4 diferenças de cancelamento esperadas |
| Diagnósticos | 85 cenários, zero diferenças nos formatos e argumentos comparados, com 6 diferenças esperadas de cancelamento |
| Ciclo do callback | 24 cenários e 8 controles externos, 6 esperas próprias detectadas no original e nenhuma na variante |

A emulação usa serviços de kernel, I²C, GPIO e filas simulados. Não comprova concorrência real, remoção durante execução, suspensão, retomada ou funcionamento da bomba. A alteração deliberada impede afirmar equivalência integral. A variante permanece offline, sem assinatura ou instalação.

## English

The stock ELF calls `enableMicroPump` from `awp1921_check_handle` on the recovery path. That function calls `cancel_delayed_work_sync` on its own `check_work`. The wait can prevent the callback that initiated it from completing. [Linux 6.12 workqueue documentation](https://docs.kernel.org/6.12/core-api/workqueue.html) describes synchronous cancellation. Static analysis and simulation identified the risk. No device failure was reproduced.

The [local variant](../variants/awp1921-worker-review/) separates pump configuration from synchronous waiting. External callers still cancel the work. The callback avoids waiting for itself and retains rescheduling. Diagnostic names are preserved.

Two ARM64 builds matched. All 35 import CRCs, 14 checked KCFI tags and compared metadata match. The 34 kernel exports came from checked source objects, with `module_layout` retained from the previous table. Raw function bytes and normalized runtime still differ.

The 1,064 simulated scenarios had no unexplained differences in compared fields after accounting for ten earlier safety differences and four expected cancellation differences. The 85 diagnostic cases had no format or argument mismatches after accounting for six cancellation differences. A separate 24-case callback test and eight external controls detected six stock self-waits and none in the variant.

Mocked services cannot establish real concurrency, removal, suspend, resume or pump operation. This intentional change prevents a claim of full equivalence. No signing or installation occurred.

## Origem e reprodução / Source and reproduction

O código deriva de [drivers/awp1921](../drivers/awp1921/) e do [ELF original e fontes consultadas](../references/nx809j-awp1921/SOURCE.md). A variante é GPL-2.0-only. / The variant is GPL-2.0-only and derives from those sources.

- Código da variante / Variant source SHA-256 `769db4f5ecbe579ee6ac54e210601e4e8aaf2220f918d67d84468e850de3dde8`
- ELF original / Stock ELF SHA-256 `7574edbb00eb8bf3fa812a950796e5acd3b266661ebb5c0dab320e370de4d101`
- Build SHA-256 `ccee8ccbed5cc09068dfa860724972a6a3139b7f43bda031adab4c9a099e16dd`
- [Relatórios reproduzíveis / Reproducible reports](../validation/awp1921-worker-review/)

Use o kernel e a configuração correspondentes, Clang Android do projeto, Python com pyelftools e Unicorn, e a tabela de provedores conferida. / Use the matching kernel and configuration, project Android Clang, Python with pyelftools and Unicorn, and the checked provider table.

~~~sh
KERNEL_SOURCE=/path/kernel KERNEL_OUT=/path/prepared-build \
PROVIDERS=/path/source-and-layout.symvers STOCK=/path/awp1921.ko \
OUT=/tmp/new-awp-worker-review TEST_PYTHON=/path/venv/bin/python \
bash tools/build_awp1921_worker_review.sh
~~~

A tabela usada foi formada por [build_source_kernel_symvers.py](../tools/build_source_kernel_symvers.py) a partir do relatório de CRCs e pela entrada `module_layout` da tabela anterior. / The table was formed from the CRC report with the script above and the previous table's `module_layout` entry. A origem do conjunto anterior está registrada nas referências de ABI do projeto. / The prior table is part of the project's ABI reference set.
